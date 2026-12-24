"""Judged in Dialect: auditing LLM relevance and nugget judges for English-variety bias.

The pipeline (``python -m p01_dialect_llm_judges.cli run --config configs/<name>.yaml``):

    data       queries, passages, NIST qrels, and system runs (TREC DL via ir_datasets,
               plain TREC-format files, or a synthetic fixture for tests)
    dialects   English-variety rewrites of each query plus single-feature ablations
    filters    drop rewrites that change the information need
    judge      UMBRELA-style 0-3 prompt, robust label parser, cached judging runner
    nuggets    AutoNuggetizer-style nugget assignment for RAG answers
    metrics    agreement with qrels, label shift, nDCG@10, Kendall tau / tau_AP,
               significance-decision agreement, dialect gaps
    ppi        prediction-powered inference (PPI, PPI++) for bias-corrected estimates
    analysis   the RQ1-RQ3 tables built from the pieces above
    pipeline   runs the stages and writes everything into a researchkit RunDir
    synthetic  fixtures and a simulated judge for tests and the offline smoke run
"""

__version__ = "0.1.0"
