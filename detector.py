"""
detector.py
Core logic for the Python Code Plagiarism Detector.

Approach:
1. AST-based structural comparison:
   - Parse code into an Abstract Syntax Tree.
   - Strip out variable/function names, string literals, and comments
     (since students often just rename variables to dodge detection).
   - Compare the resulting "structural fingerprint" using sequence matching.

2. Token-based comparison:
   - Tokenize the raw source using Python's tokenize module.
   - Keep only token TYPES (ignore exact names/values) to catch
     structural copying even after renaming.

Final similarity score = weighted average of both methods.
"""

import ast
import io
import tokenize
import difflib
from dataclasses import dataclass


@dataclass
class ComparisonResult:
    file_a: str
    file_b: str
    ast_similarity: float
    token_similarity: float
    overall_similarity: float
    verdict: str


class ASTNormalizer(ast.NodeVisitor):
    """Walks an AST and produces a normalized list of node-type tokens,
    replacing identifiers with generic placeholders so renaming
    variables/functions does not defeat the comparison."""

    def __init__(self):
        self.sequence = []
        self._name_map = {}
        self._name_counter = 0

    def _normalized_name(self, real_name):
        if real_name not in self._name_map:
            self._name_counter += 1
            self._name_map[real_name] = f"VAR{self._name_counter}"
        return self._name_map[real_name]

    def generic_visit(self, node):
        self.sequence.append(type(node).__name__)

        if isinstance(node, ast.Name):
            self.sequence.append(self._normalized_name(node.id))
        elif isinstance(node, ast.FunctionDef):
            self.sequence.append(self._normalized_name(node.name))
        elif isinstance(node, ast.arg):
            self.sequence.append(self._normalized_name(node.arg))
        elif isinstance(node, ast.Constant):
            # Keep the TYPE of constant (str/int/float/bool) but not the value,
            # since changing "hello" -> "world" shouldn't count as original work.
            self.sequence.append(f"CONST_{type(node.value).__name__}")

        super().generic_visit(node)


def get_ast_sequence(source_code):
    """Returns a normalized structural token sequence for the given source."""
    tree = ast.parse(source_code)
    normalizer = ASTNormalizer()
    normalizer.visit(tree)
    return normalizer.sequence


def get_token_sequence(source_code):
    """Returns a list of token TYPE names (ignoring actual values),
    skipping comments, whitespace, and encoding tokens."""
    tokens = []
    skip_types = {
        tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE,
        tokenize.INDENT, tokenize.DEDENT, tokenize.ENCODING,
        tokenize.ENDMARKER,
    }
    try:
        token_gen = tokenize.generate_tokens(io.StringIO(source_code).readline)
        for tok in token_gen:
            if tok.type in skip_types:
                continue
            tokens.append(tokenize.tok_name[tok.type])
    except tokenize.TokenizeError:
        pass
    return tokens


def sequence_similarity(seq_a, seq_b):
    """Returns a similarity ratio (0.0 - 1.0) between two token sequences
    using difflib's SequenceMatcher (Ratcliff/Obershelp algorithm)."""
    if not seq_a and not seq_b:
        return 1.0
    if not seq_a or not seq_b:
        return 0.0
    matcher = difflib.SequenceMatcher(None, seq_a, seq_b)
    return matcher.ratio()


def compare_files(path_a, path_b, ast_weight=0.6, token_weight=0.4):
    """Compares two Python source files and returns a ComparisonResult."""
    with open(path_a, "r", encoding="utf-8") as f:
        source_a = f.read()
    with open(path_b, "r", encoding="utf-8") as f:
        source_b = f.read()

    try:
        ast_seq_a = get_ast_sequence(source_a)
        ast_seq_b = get_ast_sequence(source_b)
        ast_sim = sequence_similarity(ast_seq_a, ast_seq_b)
    except SyntaxError:
        ast_sim = 0.0

    token_seq_a = get_token_sequence(source_a)
    token_seq_b = get_token_sequence(source_b)
    token_sim = sequence_similarity(token_seq_a, token_seq_b)

    overall = (ast_sim * ast_weight) + (token_sim * token_weight)
    verdict = classify(overall)

    return ComparisonResult(
        file_a=path_a,
        file_b=path_b,
        ast_similarity=round(ast_sim * 100, 2),
        token_similarity=round(token_sim * 100, 2),
        overall_similarity=round(overall * 100, 2),
        verdict=verdict,
    )


def classify(overall_score):
    """Turns a 0.0-1.0 score into a human-readable verdict."""
    if overall_score >= 0.85:
        return "HIGH - Likely plagiarized"
    elif overall_score >= 0.60:
        return "MEDIUM - Suspicious similarity"
    elif overall_score >= 0.35:
        return "LOW - Some structural overlap"
    return "MINIMAL - Likely original"
