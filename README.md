# Ripgrep Benchmark Lab

Benchmark comparing `ripgrep (rg)` vs `grep -R` vs `git grep` based on HN discussion: https://news.ycombinator.com/item?id=26471522

## Quick Start

```bash
git clone https://github.com/necat101/ripgrep-benchmark-lab.git
cd ripgrep-benchmark-lab
python3 benchmarks/benchmark.py
```

## What This Tests

Based on the HN discussion about ripgrep's performance claims, this lab tests:

- **Literal search** - Common case, tests Boyer-Moore optimizations
- **Regex search** - Pattern matching with character classes
- **No-match search** - Worst case, must scan entire corpus
- **Unicode search** - Tests Unicode handling (世界, emoji, etc.)
- **Many-match search** - Tests output handling with thousands of matches

Each test runs **3 trials** and validates **correctness** by comparing match counts across tools.

## Key Features

- ✅ Generates reproducible test corpus (no external downloads)
- ✅ Tests hidden files, gitignored files, binary files
- ✅ Validates correctness, not just speed (match counts must agree)
- ✅ Fair comparison with equivalent flags
- ✅ Gracefully handles missing tools
- ✅ Saves detailed JSON results

## HN Discussion Summary

**Core debate**: Is ripgrep actually faster than grep/ag/git grep, and if so, why?

**Key points from HN and BurntSushi's article:**

1. **"ripgrep is faster than {grep, ag, git grep, ucg, pt, sift}"**
   - True for most cases, but depends on workload
   - No single tool wins everywhere

2. **Why ripgrep is fast:**
   - Rust's regex engine with literal optimizations
   - Parallel directory traversal
   - Smart defaults (respects .gitignore, skips hidden/binary)
   - Memory maps vs streaming (tradeoffs)
   - SIMD-accelerated literal search

3. **Fair benchmark considerations:**
   - `rg` vs `grep -R` is NOT fair - different defaults
   - Use `rg -uuu` to match `grep -R` behavior (search everything)
   - `git grep` only searches tracked files (huge advantage)
   - Counting lines is expensive (some tools do it by default)

4. **Unicode support:**
   - ripgrep has proper Unicode support that's fast
   - GNU grep slows down significantly with Unicode
   - Many tools claim Unicode support but pay performance penalty

5. **"Fastest" depends on:**
   - Corpus size and structure
   - Pattern type (literal vs regex)
   - Match frequency (many vs few)
   - Whether files are in page cache
   - Tool defaults (what's being searched)

## Test Corpus

Generated automatically, includes:
- 200 small source-like files (JavaScript with patterns)
- 3 large log files (5,000 lines each)
- Unicode text (Chinese, Russian, Greek, Arabic, emoji)
- Hidden files and directories
- Binary files
- Gitignored files (*.log, *.tmp)

Total: ~450 files, ~1.2 MB

## Example Results

```
Scenario: literal_search
  ripgrep  : 0.0123s (20 matches)
  grep     : 0.0937s (20 matches)
  git grep : 0.0582s (20 matches)

Scenario: unicode_search  
  ripgrep  : 0.0156s (1 match)
  grep     : 0.2569s (1 match)  # Unicode slows grep significantly
  git grep : 0.0509s (1 match)
```

**Key observation**: Match counts are identical across tools when configured fairly - validating correctness, not just speed.

## Documentation

- **HN Thread**: https://news.ycombinator.com/item?id=26471522
- **Ripgrep Article**: https://burntsushi.net/ripgrep/
- **Ripgrep Guide**: https://github.com/BurntSushi/ripgrep/blob/master/GUIDE.md
- **GNU Grep**: https://man7.org/linux/man-pages/man1/grep.1.html
- **Git Grep**: https://git-scm.com/docs/git-grep

## License

MIT
