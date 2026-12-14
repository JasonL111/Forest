"""Every name the 资料 page shows for a frontmatter key, in one place.

Only what is shown changes: the keys in a person file stay as written, so
old libraries and other tools keep working.  ``field_label`` turns a key into
its label; ``key_for_name`` goes the other way for 「添加资料」, so typing
「生日」 or "Birthday" finds ``birthday`` instead of adding a second field.
"""

from __future__ import annotations

import re

# Built-in fields, always shown on the 资料 page (except the hidden ones).
FIELD_LABELS: dict[str, str] = {
    "name": "姓名",
    "aliases": "别名",
    "tags": "标签",
    "email": "邮箱",
    "phone": "手机",
    "role": "职位",
    "org": "单位",
    "field": "领域",
    "met": "认识日期",
    "met_via": "经过",
    "introduced_by": "介绍人",
    "hometown": "家乡",
    "birthday": "生日",
    "location": "常驻地",
    "language": "语言",
    "last_contact": "上次联系",
    "next_contact": "下次联系",
    "next_reason": "理由",
}

GROUP_IDENTITY, GROUP_CONTACT, GROUP_WORK, GROUP_MET, GROUP_OTHER = (
    "身份", "联系方式", "工作", "相识", "其他")
PROMISES = "答应过的事"

# Keys people often add by hand.  A key here shows only when a file has it.
# Matching ignores case, and "-", "_" or spaces between words.  No label here
# repeats a built-in field's, so two rows never read the same.
EXTRA_LABELS: dict[str, str] = {
    "timezone": "时区",         # was built in until 常驻地 took its place
    "nickname": "昵称", "gender": "性别", "pronouns": "代词", "age": "年龄",
    "birthplace": "出生地", "city": "城市", "country": "国家",
    "address": "地址", "home_address": "家庭住址", "nationality": "国籍",
    "school": "学校", "university": "大学", "college": "学院", "major": "专业",
    "degree": "学位", "education": "教育背景", "graduation": "毕业年份",
    "class": "班级", "company": "公司", "department": "部门", "title": "职称",
    "position": "岗位", "industry": "行业", "website": "网站", "homepage": "主页",
    "blog": "博客", "wechat": "微信", "weixin": "微信", "qq": "QQ",
    "linkedin": "LinkedIn", "twitter": "Twitter", "github": "GitHub",
    "weibo": "微博", "telegram": "Telegram", "whatsapp": "WhatsApp",
    "tel": "电话", "telephone": "电话",
    "work_phone": "工作电话", "home_phone": "家庭电话", "fax": "传真",
    "work_email": "工作邮箱", "personal_email": "私人邮箱",
    "spouse": "配偶", "partner": "伴侣", "children": "子女", "kids": "子女",
    "family": "家人", "hobbies": "爱好", "interests": "兴趣", "food": "饮食",
    "diet": "饮食", "allergies": "过敏", "religion": "宗教",
    "anniversary": "纪念日", "notes": "备注", "note": "备注", "source": "来源",
    "status": "状态", "relationship": "关系", "relation": "关系",
}

# Empty fields with these keys are not shown: they come from older templates
# and are no longer built in.  A filled-in one shows under 其他 like any other.
RETIRED_WHEN_EMPTY = {"timezone"}

PLACEHOLDERS = {"email": "添加邮箱…", "phone": "添加号码…"}
BAD_HINTS = {"email": "要像 name@example.com", "phone": "至少要有 3 位数字"}
BAD_DATE = "要写成 YYYY-MM-DD 或留空"

# 「添加资料」
ADD_FIELD = "＋ 添加资料"
ADD_FIELD_TITLE = "添加资料"
ADD_FIELD_TEXT = "新的一项会加在「其他」最下面。名称可以写中文，比如「微信」或「爱吃的菜」。"
ADD_FIELD_NAME, ADD_FIELD_VALUE = "名称", "内容"
ADD_FIELD_OK = "添加"
REMOVE_FIELD_TIP = "删除这一项（保存后生效）"
ERR_NAME_EMPTY = "请填写名称"
ERR_NAME_FORM = "名称只能用文字、数字、- 和 _，并且不能以数字开头"
MSG_FIELD_EXISTS = "「{label}」已经有了，已经填进去"


def _norm(key: str) -> str:
    return "_".join(key.casefold().replace("-", " ").replace("_", " ").split())


def field_label(key: str) -> str:
    """The Chinese label for a frontmatter key; an unknown key as written."""
    if key in FIELD_LABELS:
        return FIELD_LABELS[key]
    norm = _norm(key)
    return FIELD_LABELS.get(norm) or EXTRA_LABELS.get(norm) or key


_BY_NAME: dict[str, str] = {}
for _k, _lab in EXTRA_LABELS.items():            # the first key for a label wins
    _BY_NAME.setdefault(_norm(_lab), _k)
    _BY_NAME[_k] = _k
for _k, _lab in FIELD_LABELS.items():            # built-ins win over everything
    _BY_NAME[_norm(_lab)] = _k
    _BY_NAME[_k] = _k
_KEY_OK = re.compile(r"^[^\W\d][\w\-]*$")


def key_for_name(name: str, existing: list[str] = ()) -> str | None:
    """The key to store a field the user named ``name`` under.

    A label or key we know maps to its key (「生日」 → ``birthday``); a key
    already in the file, written another way, is reused; anything else is the
    name itself with spaces turned into ``_``.  None if it can't be a key."""
    norm = _norm(name)
    if not norm:
        return None
    for k in existing:
        if _norm(k) == norm or _norm(field_label(k)) == norm:
            return k
    if norm in _BY_NAME:
        return _BY_NAME[norm]
    key = "_".join(name.split())
    return key if _KEY_OK.match(key) else None
