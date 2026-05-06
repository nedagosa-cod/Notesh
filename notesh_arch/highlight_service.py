import re

from pygments.lexers import TsxLexer
from pygments.token import Token


class HighlightService:
    HIGHLIGHT_TAGS = [
        "code_kw",
        "code_str",
        "code_tag",
        "code_attr",
        "code_comm",
        "code_num",
        "code_op",
        "code_func",
        "code_type",
        "code_var",
    ]

    RAISE_ORDER = [
        "code_op",
        "code_num",
        "code_kw",
        "code_var",
        "code_func",
        "code_type",
        "code_attr",
        "code_tag",
        "code_str",
        "code_comm",
    ]

    def refresh(self, app):
        for ta in app.text_areas.values():
            content = ta.get("1.0", "end")
            for tag in self.HIGHLIGHT_TAGS:
                ta.tag_remove(tag, "1.0", "end")

            for match in re.finditer(r"```(.*?)```", content, re.DOTALL):
                block_start_idx = ta.index(f"1.0 + {match.start()} c")
                block_end_idx = ta.index(f"1.0 + {match.end()} c")
                ta.tag_add("code_block", block_start_idx, block_end_idx)

                block_content = match.group(1)
                if not block_content.strip():
                    continue

                offset = match.start() + 3
                lexer = TsxLexer()
                tokens = list(lexer.get_tokens(block_content))

                current_offset = offset
                for token_type, value in tokens:
                    token_len = len(value)
                    t_start = ta.index(f"1.0 + {current_offset} c")
                    t_end = ta.index(f"1.0 + {current_offset + token_len} c")
                    tag = self.get_tag_for_token(token_type)
                    if tag:
                        ta.tag_add(tag, t_start, t_end)
                    current_offset += token_len

            for tag in self.RAISE_ORDER:
                ta.tag_raise(tag)

    def get_tag_for_token(self, token_type):
        if token_type in Token.Keyword or token_type in Token.Keyword.Declaration:
            return "code_kw"
        if token_type in Token.Literal.String:
            return "code_str"
        if token_type in Token.Name.Tag:
            return "code_tag"
        if token_type in Token.Name.Attribute:
            return "code_attr"
        if token_type in Token.Comment:
            return "code_comm"
        if token_type in Token.Number:
            return "code_num"
        if token_type in Token.Operator:
            return "code_op"
        if token_type in Token.Name.Function or token_type in Token.Name.Builtin:
            return "code_func"
        if token_type in Token.Name.Type or token_type in Token.Name.Class or token_type in Token.Keyword.Type:
            return "code_type"
        if token_type in Token.Name.Variable or token_type in Token.Name.Other:
            return "code_var"
        return None
