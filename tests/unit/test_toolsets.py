"""MCP_TOOLSETS: coarse tool groups (workbench-backlog#160).

``MCP_TOOLSETS`` (or ``--toolsets``) selects one or more named groups of the raw domain
tags the tools already carry, switching ``tools/list`` to an allowlist of just those
tools so a client with a tool budget (Cursor warns past 40, across all servers) sees
fewer. Resources and prompts stay listed regardless, and ``MCP_READ_ONLY`` still applies
after the selection and only ever removes tools. Unset or ``all`` lists every tool. An
unknown group name exits 2 with the valid list.

Each case boots a real ``Client(mcp)`` so the env → lifespan → ``_apply_toolsets`` wiring
is exercised, and restores the module-level server's visibility transforms afterwards.
"""

from __future__ import annotations

from unittest.mock import patch

import pytest
from click.testing import CliRunner
from fastmcp import Client

from mcp_gitlab import main
from mcp_gitlab.servers import prompts, resources  # noqa: F401 — registers decorators
from mcp_gitlab.servers.gitlab import (
    TOOLSET_GROUPS,
    ToolSelectionError,
    UnknownToolsetError,
    mcp,
    parse_toolsets,
    validate_tool_selection,
)

# Non-domain tags every tool carries; the remainder is its one or two domain tags.
_FRAME_TAGS = {"gitlab", "read", "write"}

# The five tools that legitimately carry two domain tags, so they are listed in two
# groups. Any other double-tagged tool would break the group map.
_DOUBLE_TAGGED = {
    "gitlab_approve_mr",
    "gitlab_unapprove_mr",
    "gitlab_get_mr_approvals",
    "gitlab_list_mr_pipelines",
    "gitlab_list_mr_commits",
}

# Per group: (tools listed, tools listed under read-only). Verified against the server.
_EXPECTED = {
    "code": (12, 9),
    "review": (29, 9),
    "ci": (18, 6),
    "issues": (5, 2),
    "release": (9, 4),
    "admin": (23, 7),
}
_ALL_TOOLS = 91
_ALL_READ_ONLY = 34
_RESOURCES = 7
_PROMPTS = 6


async def _boot(
    monkeypatch,
    toolsets: str | None,
    *,
    read_only: bool = False,
    tools: str | None = None,
    exclude: str | None = None,
) -> tuple[set[str], int, int]:
    """Boot ``mcp`` through a real client with the given MCP_TOOLSETS / MCP_TOOLS /
    MCP_EXCLUDE_TOOLS / MCP_READ_ONLY env and return (tool names, resource count, prompt
    count), restoring visibility afterwards."""
    monkeypatch.setenv("GITLAB_URL", "https://gitlab.example.com")
    monkeypatch.setenv("GITLAB_TOKEN", "test-token")
    monkeypatch.delenv("GITLAB_READ_ONLY", raising=False)
    monkeypatch.delenv("MCP_READ_ONLY", raising=False)
    monkeypatch.delenv("MCP_TOOLSETS", raising=False)
    if toolsets is not None:
        monkeypatch.setenv("MCP_TOOLSETS", toolsets)
    if tools is not None:
        monkeypatch.setenv("MCP_TOOLS", tools)
    if exclude is not None:
        monkeypatch.setenv("MCP_EXCLUDE_TOOLS", exclude)
    if read_only:
        monkeypatch.setenv("MCP_READ_ONLY", "true")
    tx = len(mcp._transforms)
    instructions = mcp.instructions
    try:
        async with Client(mcp) as client:
            tools = {t.name for t in await client.list_tools()}
            res = len(await client.list_resources())
            prm = len(await client.list_prompts())
        return tools, res, prm
    finally:
        del mcp._transforms[tx:]
        mcp.instructions = instructions


# ── the group map ──────────────────────────────────────────────────────


async def test_every_domain_tag_belongs_to_exactly_one_group():
    """Every raw domain tag is covered by exactly one group, and no group names a tag no
    tool carries — so the map and the decorators cannot drift apart. Only the five
    known double-tagged tools carry two domain tags."""
    all_tools = await mcp._list_tools()
    domain_tags = {t for tool in all_tools for t in (set(tool.tags) - _FRAME_TAGS)}
    for tool in all_tools:
        extra = set(tool.tags) - _FRAME_TAGS
        if len(extra) > 1:
            assert tool.name in _DOUBLE_TAGGED, tool.name
            assert len(extra) == 2, tool.name
    group_tags = [tag for tags in TOOLSET_GROUPS.values() for tag in tags]
    assert len(group_tags) == len(set(group_tags)), "a tag appears in two groups"
    assert set(group_tags) == domain_tags


# ── selection ────────────────────────────────────────────────────────────


@pytest.mark.parametrize("group", sorted(_EXPECTED))
async def test_group_lists_expected_tools(monkeypatch, group):
    tools, res, prm = await _boot(monkeypatch, group)
    assert len(tools) == _EXPECTED[group][0]
    assert (res, prm) == (_RESOURCES, _PROMPTS)


async def test_review_group_is_under_cursor_tool_limit(monkeypatch):
    """T3.4: a single-job review selection must list fewer than Cursor's 40-tool warning."""
    tools, _, _ = await _boot(monkeypatch, "review")
    assert len(tools) == 29 < 40


@pytest.mark.parametrize(("raw", "expected"), [("code,review", 40), ("review,ci", 46)])
async def test_documented_pairs_reach_the_tool_limit(monkeypatch, raw, expected):
    """The two-group pairs the README warns about: shared double-tagged tools are counted
    once, so these land exactly at/over 40."""
    tools, _, _ = await _boot(monkeypatch, raw)
    assert len(tools) == expected


@pytest.mark.parametrize("raw", [None, "", "  ", "all", "code,all"])
async def test_unset_or_all_lists_everything(monkeypatch, raw):
    tools, res, prm = await _boot(monkeypatch, raw)
    assert len(tools) == _ALL_TOOLS
    assert (res, prm) == (_RESOURCES, _PROMPTS)


async def test_multiple_groups_union(monkeypatch):
    tools, _, _ = await _boot(monkeypatch, "issues,release")
    assert len(tools) == _EXPECTED["issues"][0] + _EXPECTED["release"][0]


# ── read-only still wins after the allowlist ──────────────────────────────


@pytest.mark.parametrize("group", sorted(_EXPECTED))
async def test_group_plus_read_only_drops_writes(monkeypatch, group):
    all_tools = await mcp._list_tools()
    write_names = {t.name for t in all_tools if "write" in t.tags}
    tools, _, _ = await _boot(monkeypatch, group, read_only=True)
    assert len(tools) == _EXPECTED[group][1]
    assert not (tools & write_names)


async def test_all_plus_read_only_lists_every_read_tool(monkeypatch):
    tools, _, _ = await _boot(monkeypatch, "all", read_only=True)
    assert len(tools) == _ALL_READ_ONLY


# ── parsing / validation ──────────────────────────────────────────────────


@pytest.mark.parametrize("raw", [None, "", "   ", "all", "ALL", " code , all "])
def test_parse_none_means_no_filter(raw):
    assert parse_toolsets(raw) is None


def test_parse_trims_and_lowercases():
    assert parse_toolsets(" Code , REVIEW ") == set(TOOLSET_GROUPS["code"]) | set(
        TOOLSET_GROUPS["review"]
    )


def test_parse_unknown_raises_with_valid_list():
    with pytest.raises(UnknownToolsetError) as exc:
        parse_toolsets("code,bogus")
    message = str(exc.value)
    assert "bogus" in message
    for name in [*TOOLSET_GROUPS, "all"]:
        assert name in message


def test_cli_unknown_toolset_exits_2():
    # main() writes MCP_TOOLSETS into os.environ; patch.dict restores it so the bad value
    # does not leak into later tests (CliRunner's env= would not).
    with patch.dict(
        "os.environ",
        {"GITLAB_URL": "https://gitlab.example.com", "GITLAB_TOKEN": "t"},
        clear=False,
    ):
        result = CliRunner().invoke(main, ["--toolsets", "bogus"])
    assert result.exit_code == 2
    assert "bogus" in result.output
    assert "code" in result.output


# ── MCP_TOOLS / MCP_EXCLUDE_TOOLS: filtering by tool name (workbench-backlog#80) ──────
#
# Order: the MCP_TOOLSETS selection, narrowed to MCP_TOOLS when set, minus MCP_EXCLUDE_TOOLS;
# MCP_READ_ONLY still hides write tools last. A valid name the earlier steps already removed
# has no effect. An unknown name, or a selection that lists no tool, exits 2.

_GET_MR, _LIST_MRS, _MERGE_MR = "gitlab_get_mr", "gitlab_list_mrs", "gitlab_merge_mr"
_GET_ISSUE, _CREATE_ISSUE = "gitlab_get_issue", "gitlab_create_issue"


async def test_tools_include_only(monkeypatch):
    tools, res, prm = await _boot(monkeypatch, None, tools=f" {_GET_MR} , {_LIST_MRS} ,")
    assert tools == {_GET_MR, _LIST_MRS}
    assert (res, prm) == (_RESOURCES, _PROMPTS)


async def test_exclude_only(monkeypatch):
    tools, res, prm = await _boot(monkeypatch, None, exclude=f"{_GET_MR}, {_MERGE_MR}")
    assert len(tools) == _ALL_TOOLS - 2
    assert not tools & {_GET_MR, _MERGE_MR}
    assert (res, prm) == (_RESOURCES, _PROMPTS)


async def test_include_and_exclude_exclude_wins(monkeypatch):
    tools, _, _ = await _boot(
        monkeypatch,
        None,
        tools=f"{_GET_MR},{_LIST_MRS},{_MERGE_MR}",
        exclude=f"{_LIST_MRS},{_MERGE_MR}",
    )
    assert tools == {_GET_MR}


async def test_tools_narrow_toolsets_to_the_intersection(monkeypatch):
    """_GET_MR is valid but outside `issues`, so it has no effect (not an error)."""
    tools, res, prm = await _boot(monkeypatch, "issues", tools=f"{_GET_ISSUE},{_GET_MR}")
    assert tools == {_GET_ISSUE}
    assert (res, prm) == (_RESOURCES, _PROMPTS)


async def test_exclude_trims_toolsets(monkeypatch):
    tools, _, _ = await _boot(monkeypatch, "issues", exclude=f"{_CREATE_ISSUE},{_GET_MR}")
    assert len(tools) == _EXPECTED["issues"][0] - 1
    assert _CREATE_ISSUE not in tools


async def test_tools_with_read_only_still_hides_writes(monkeypatch):
    tools, _, _ = await _boot(
        monkeypatch, None, tools=f"{_GET_ISSUE},{_CREATE_ISSUE}", read_only=True
    )
    assert tools == {_GET_ISSUE}


@pytest.mark.parametrize(
    ("toolsets", "tools"),
    [(None, f"{_GET_ISSUE},{_CREATE_ISSUE}"), ("issues", None)],
    ids=["MCP_TOOLS", "MCP_TOOLSETS"],
)
async def test_read_only_survives_a_re_entered_lifespan(monkeypatch, toolsets, tools):
    """Entering the lifespan twice on one server must not let the second allowlist land after
    the first read-only disable: the lock is re-appended last on every entry."""
    monkeypatch.setenv("GITLAB_URL", "https://gitlab.example.com")
    monkeypatch.setenv("GITLAB_TOKEN", "test-token")
    monkeypatch.setenv("MCP_READ_ONLY", "true")
    for var, value in (("MCP_TOOLSETS", toolsets), ("MCP_TOOLS", tools)):
        if value is None:
            monkeypatch.delenv(var, raising=False)
        else:
            monkeypatch.setenv(var, value)
    tx = len(mcp._transforms)
    instructions = mcp.instructions
    try:
        for _ in range(2):
            async with Client(mcp) as client:
                listed = {t.name for t in await client.list_tools()}
        assert _GET_ISSUE in listed
        assert _CREATE_ISSUE not in listed
        write_names = {t.name for t in await _registered_tools() if "write" in t.tags}
        assert not listed & write_names
    finally:
        del mcp._transforms[tx:]
        mcp.instructions = instructions


async def test_blank_name_lists_change_nothing(monkeypatch):
    """Unset, empty and separator-only values: every tool listed, in the same order."""
    names = []
    for tools_env, exclude_env in [(None, None), ("", ""), ("  ", " , ")]:
        monkeypatch.setenv("GITLAB_URL", "https://gitlab.example.com")
        monkeypatch.setenv("GITLAB_TOKEN", "test-token")
        for var, value in (("MCP_TOOLS", tools_env), ("MCP_EXCLUDE_TOOLS", exclude_env)):
            if value is None:
                monkeypatch.delenv(var, raising=False)
            else:
                monkeypatch.setenv(var, value)
        tx = len(mcp._transforms)
        try:
            async with Client(mcp) as client:
                names.append([t.name for t in await client.list_tools()])
        finally:
            del mcp._transforms[tx:]
    assert len(names[0]) == _ALL_TOOLS
    assert names[0] == names[1] == names[2]


async def _registered_tools():
    return await mcp.local_provider.list_tools()


@pytest.mark.parametrize(
    ("include", "exclude", "bad"),
    [("gitlab_nope", None, "gitlab_nope"), (None, f"{_GET_MR}, gitlab_gone", "gitlab_gone")],
)
async def test_validate_unknown_name_raises_naming_it(include, exclude, bad):
    with pytest.raises(ToolSelectionError) as exc:
        validate_tool_selection(await _registered_tools(), None, include, exclude, read_only=False)
    assert bad in str(exc.value)
    assert _GET_MR not in str(exc.value)


async def test_validate_empty_selection_raises():
    tools = await _registered_tools()
    every = ",".join(t.name for t in tools)
    for kwargs in (
        {"toolsets": "issues", "include": _GET_MR, "exclude": None, "read_only": False},
        {"toolsets": None, "include": None, "exclude": every, "read_only": False},
        {"toolsets": None, "include": _CREATE_ISSUE, "exclude": None, "read_only": True},
    ):
        with pytest.raises(ToolSelectionError, match="no tools"):
            validate_tool_selection(tools, **kwargs)


async def test_validate_valid_selection_passes():
    validate_tool_selection(
        await _registered_tools(), "issues", f"{_GET_ISSUE},{_GET_MR}", None, read_only=True
    )


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        (["--tools", f"{_GET_MR},bogus_tool"], "bogus_tool"),
        (["--exclude-tools", "other_bogus"], "other_bogus"),
        (["--toolsets", "issues", "--tools", _GET_MR], "no tools"),
        (["--read-only", "--tools", _CREATE_ISSUE], "no tools"),
    ],
)
def test_cli_bad_tool_selection_exits_2(argv, expected):
    with patch.dict(
        "os.environ",
        {"GITLAB_URL": "https://gitlab.example.com", "GITLAB_TOKEN": "t"},
        clear=False,
    ):
        result = CliRunner().invoke(main, argv)
    assert result.exit_code == 2
    assert expected in result.output
