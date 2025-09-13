import re

SQL_SELECT_RE = re.compile(
    r"""(?isx)                # i = case-insensitive, s = dotall, x = verbose
    (?:^|```(?:sql)?\s*)      # start or start of a fenced block
    (                         # capture the query
      \s*select\b             # must start with SELECT
      .*?                     # lazily grab everything
    )                         # end capture
    (?:;|\s*```|\s*$)         # stop at semicolon, fence end, or string end
    """
)

DANGEROUS_RE = re.compile(r"\b(insert|update|delete|drop|alter|truncate|create|grant|revoke)\b", re.I)

def parse_and_clean_sql(sql_like) -> str:
    """
    Accepts messy tool-arg content and returns a single cleaned SELECT statement.
    Handles:
      - plain SQL strings
      - ```sql fenced``` code blocks
      - extra narration before/after
    Rejects:
      - non-strings
      - multiple statements
      - non-SELECT / dangerous keywords
    """
    if not isinstance(sql_like, str):
        raise ValueError(f"`sql` must be a string; got {type(sql_like)}")

    text = sql_like.strip()

    # Remove common surrounding quotes
    if (text.startswith('"') and text.endswith('"')) or (text.startswith("'") and text.endswith("'")):
        text = text[1:-1].strip()

    # If it’s a fenced block, or contains narration, extract the first SELECT… up to ;/end
    m = SQL_SELECT_RE.search(text)
    if not m:
        raise ValueError("Could not find a valid SELECT statement in the provided text.")

    query = m.group(1).strip()

    # If the model forgot a trailing semicolon, add one for consistency (optional)
    if not query.endswith(";"):
        query += ";"

    # Normalize whitespace
    query = re.sub(r"[ \t]+", " ", query).strip()

    # Safety checks
    if not query.lower().startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")
    if DANGEROUS_RE.search(query):
        raise ValueError("Query contains non-read-only keywords. Only SELECT is allowed.")
    if ";" in query[:-1]:
        # Extra semicolons suggest multiple statements
        raise ValueError("Multiple statements detected; only a single SELECT statement is allowed.")

    return query