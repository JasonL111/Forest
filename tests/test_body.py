import pytest

from forest.vault import body as b

BODY = """\

## 一句话
测试

## 往来记录          （新的在最上面，每行：日期 + 场合 + 内容）
- 2027-02-06 office hour 问了样地设计
- 2027-01-14 第一节课 自我介绍

## 送礼记录
| 日期 | 送了什么 | 场合 | 反应 |
|---|---|---|---|
| 2027-02-06 | 枫糖 | office hour | 喜欢 |

## 答应过的事        （- [ ] 任务列表）
- [ ] 整理照片
- [x] 还书
* [ ] 星号也算

## 引荐
"""


def test_sections_and_titles():
    lines = b.split_lines(BODY)
    titles = [s.title for s in b.sections(lines)]
    assert titles == ["一句话", "往来记录", "送礼记录", "答应过的事", "引荐"]
    assert b.heading_title("往来记录          （新的在最上面）") == "往来记录"
    assert b.heading_title("往来记录（附注）") == "往来记录"


def test_headings_inside_code_fence_are_ignored():
    text = "## 往来记录\n```\n## 往来记录\n```\n- 2027-01-01 x\n"
    secs = b.sections(b.split_lines(text))
    assert len(secs) == 1


def test_add_contact_on_top():
    out = b.add_contact(BODY, "2027-03-01", "微信", "约了下周见")
    assert out == BODY.replace(
        "- 2027-02-06 office hour",
        "- 2027-03-01 微信 约了下周见\n- 2027-02-06 office hour",
    )


def test_add_contact_keeps_existing_bullet_style():
    body = "## 往来记录\n\n* 2027-01-01 a\n"
    assert b.add_contact(body, "2027-02-02", "", "b") == "## 往来记录\n\n* 2027-02-02 b\n* 2027-01-01 a\n"
    body = "## 往来记录\n2027-01-01 a\n"
    assert b.add_contact(body, "2027-02-02", "x") == "## 往来记录\n2027-02-02 x\n2027-01-01 a\n"


def test_add_contact_empty_section():
    body = "## 往来记录\n\n## 送礼记录\n"
    assert b.add_contact(body, "2027-03-01", "电话") == "## 往来记录\n- 2027-03-01 电话\n\n## 送礼记录\n"
    body = "## 往来记录\n## 送礼记录\n"
    assert b.add_contact(body, "2027-03-01", "电话") == "## 往来记录\n- 2027-03-01 电话\n## 送礼记录\n"


def test_add_contact_at_eof_without_newline():
    assert b.add_contact("## 往来记录", "2027-03-01", "x") == "## 往来记录\n- 2027-03-01 x"


def test_add_contact_missing_section_appends():
    out = b.add_contact("## 一句话\n测试\n", "2027-03-01", "x", "y")
    assert out == "## 一句话\n测试\n\n## 往来记录\n\n- 2027-03-01 x y\n"


def test_add_contact_crlf_and_multiline_input():
    body = "## 往来记录\r\n- 2027-01-01 a\r\n"
    out = b.add_contact(body, "2027-02-02", "场合", "第一行\n第二行", newline="\r\n")
    assert out == "## 往来记录\r\n- 2027-02-02 场合 第一行 第二行\r\n- 2027-01-01 a\r\n"


def test_add_gift_appends_row():
    out = b.add_gift(BODY, "2027-03-01", "书 | 两本", "生日", "")
    assert "| 2027-02-06 | 枫糖 | office hour | 喜欢 |\n| 2027-03-01 | 书 \\| 两本 | 生日 |  |\n\n## 答应过的事" in out
    assert out.replace("| 2027-03-01 | 书 \\| 两本 | 生日 |  |\n", "") == BODY


def test_add_gift_creates_table():
    body = "## 送礼记录\n\n## 答应过的事\n"
    out = b.add_gift(body, "2027-03-01", "茶叶", "春节", "很开心")
    assert out == (
        "## 送礼记录\n\n"
        "| 日期 | 送了什么 | 场合 | 反应 |\n|---|---|---|---|\n"
        "| 2027-03-01 | 茶叶 | 春节 | 很开心 |\n\n"
        "## 答应过的事\n"
    )


def test_add_gift_header_only_table():
    body = "## 送礼记录\n| 日期 | 送了什么 | 场合 | 反应 |\n|---|---|---|---|\n"
    out = b.add_gift(body, "2027-03-01", "茶叶")
    assert out == body + "| 2027-03-01 | 茶叶 |  |  |\n"


def test_add_gift_missing_section():
    out = b.add_gift("## 一句话\n", "2027-03-01", "茶叶")
    assert out.endswith("## 送礼记录\n\n| 日期 | 送了什么 | 场合 | 反应 |\n|---|---|---|---|\n| 2027-03-01 | 茶叶 |  |  |\n")


def test_tasks_list_and_toggle():
    tasks = b.list_tasks(BODY)
    assert [(t.done, t.text) for t in tasks] == [(False, "整理照片"), (True, "还书"), (False, "星号也算")]
    out = b.set_task(BODY, tasks[0].line, tasks[0].raw, True)
    assert out == BODY.replace("- [ ] 整理照片", "- [x] 整理照片")
    out2 = b.set_task(out, tasks[1].line, tasks[1].raw, False)
    assert out2 == out.replace("- [x] 还书", "- [ ] 还书")
    assert b.set_task(BODY, tasks[1].line, tasks[1].raw, True) == BODY


def test_toggle_refuses_when_line_changed():
    tasks = b.list_tasks(BODY)
    edited = BODY.replace("- [ ] 整理照片", "- [ ] 整理照片（改过）")
    with pytest.raises(b.LineMismatch):
        b.set_task(edited, tasks[0].line, tasks[0].raw, True)
    with pytest.raises(b.LineMismatch):
        b.set_task(BODY, 999, tasks[0].raw, True)


def test_tasks_only_in_promises_section():
    body = "## 关心的事\n- [ ] 不算\n## 答应过的事\n- [ ] 算\n"
    assert [t.text for t in b.list_tasks(body)] == ["算"]
