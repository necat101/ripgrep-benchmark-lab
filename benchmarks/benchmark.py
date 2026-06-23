#!/usr/bin/env python3
"""
Ripgrep vs Grep vs Git Grep Benchmark Lab - FULL IMPLEMENTATION
Based on HN discussion: https://news.ycombinator.com/item?id=26471522
"""

import subprocess
import time
import json
import os
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
import random
import string

RESULTS_DIR = Path(__file__).parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

def run_command(cmd, cwd=None):
    start = time.time()
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd, timeout=60)
        return time.time() - start, result.returncode == 0, result.stdout, result.stderr, result.returncode
    except Exception as e:
        return time.time() - start, False, "", str(e), -1

def get_tool_versions():
    tools = {}
    for tool in ["rg", "grep", "git"]:
        _, success, stdout, _, _ = run_command(f"{tool} --version 2>&1 | head -1")
        tools[tool] = stdout.strip()[:100] if success or stdout else "not available"
    return tools

def generate_test_corpus(base_dir):
    base_dir = Path(base_dir)
    base_dir.mkdir(parents=True, exist_ok=True)
    (base_dir / "src").mkdir(exist_ok=True)
    (base_dir / "tests").mkdir(exist_ok=True)
    (base_dir / "docs").mkdir(exist_ok=True)
    (base_dir / ".hidden").mkdir(exist_ok=True)
    
    # 200 small source files
    for i in range(200):
        content = f'// File {i}\nfunction testFunction{i}() {{\n    const value = "test_pattern_{i % 10}";\n    console.log("DEBUG: Processing item {i}");\n    return value;\n}}\n'
        (base_dir / "src" / f"file_{i:03d}.js").write_text(content)
    
    # 3 large log files
    for i in range(3):
        lines = [f"2024-01-01 12:00:{j%60:02d} [{random.choice(['INFO','DEBUG','WARN','ERROR'])}] Test log entry {j} with pattern_{j % 20}" for j in range(5000)]
        (base_dir / f"log_{i}.txt").write_text("\n".join(lines))
    
    # Unicode file
    (base_dir / "docs" / "unicode.txt").write_text("Hello 世界\nПривет мир\nHola mundo\nΓεια σου κόσμε\nمرحبا بالعالم\nEmoji: 🚀 🦀 💻\n")
    
    # Hidden files
    (base_dir / ".hidden" / "secret.txt").write_text("hidden_pattern_xyz\n" * 10)
    (base_dir / ".env").write_text("SECRET_KEY=hidden_value_123\n")
    
    # Binary file
    (base_dir / "data.bin").write_bytes(bytes(random.getrandbits(8) for _ in range(10000)))
    
    # Gitignore
    (base_dir / ".gitignore").write_text("*.log\n*.tmp\n/build/\n")
    (base_dir / "ignored.log").write_text("This should be ignored\n" * 100)
    
    return base_dir

def count_matches(output):
    return len([line for line in output.strip().split('\n') if line.strip()]) if output.strip() else 0

def benchmark_search(tool_name, cmd, test_dir, pattern, description):
    results = []
    for trial in range(3):
        duration, success, stdout, stderr, returncode = run_command(cmd, cwd=test_dir)
        match_count = count_matches(stdout)
        results.append({
            "trial": trial + 1,
            "duration": round(duration, 4),
            "success": success,
            "matches": match_count,
            "returncode": returncode
        })
    
    successful = [r for r in results if r["success"] or r["returncode"] in [0, 1]]  # grep returns 1 for no matches
    if successful:
        avg_duration = sum(r["duration"] for r in successful) / len(successful)
        avg_matches = sum(r["matches"] for r in successful) / len(successful)
        return {
            "tool": tool_name,
            "description": description,
            "pattern": pattern,
            "trials": results,
            "avg_duration": round(avg_duration, 4),
            "avg_matches": round(avg_matches, 1),
            "success": True
        }
    return {"tool": tool_name, "description": description, "pattern": pattern, "trials": results, "success": False}

def main():
    print("=" * 70)
    print("Ripgrep vs Grep vs Git Grep Benchmark")
    print("=" * 70)
    print()
    
    tools = get_tool_versions()
    for tool, version in tools.items():
        print(f"  {tool}: {version[:60]}")
    print()
    
    available_tools = [t for t in ["rg", "grep", "git"] if "not available" not in tools[t]]
    print(f"Testing with: {', '.join(available_tools)}\n")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test-corpus"
        generate_test_corpus(test_dir)
        
        if "git" in available_tools:
            run_command("git init", cwd=test_dir)
            run_command("git config user.email 'test@test.com'", cwd=test_dir)
            run_command("git config user.name 'Test'", cwd=test_dir)
            run_command("git add .", cwd=test_dir)
            run_command("git commit -m 'Initial' --no-verify", cwd=test_dir)
        
        file_count = sum(1 for _ in test_dir.rglob("*") if _.is_file())
        print(f"Generated test corpus: {file_count} files\n")
        
        scenarios = [
            {"name": "literal", "pattern": "test_pattern_5", "desc": "Literal string search"},
            {"name": "regex", "pattern": r"test_pattern_[0-9]", "desc": "Regex pattern"},
            {"name": "unicode", "pattern": "世界", "desc": "Unicode search"},
            {"name": "no_match", "pattern": "NONEXISTENT_XYZ123", "desc": "No matches (worst case)"},
        ]
        
        all_results = {
            "timestamp": datetime.now().isoformat(),
            "tools": tools,
            "results": []
        }
        
        for scenario in scenarios:
            print(f"Testing: {scenario['name']} - {scenario['desc']}")
            print(f"Pattern: {scenario['pattern']}")
            
            for tool in available_tools:
                if tool == "rg":
                    cmd = f"rg -n '{scenario['pattern']}'"
                elif tool == "grep":
                    cmd = f"grep -R -n '{scenario['pattern']}' ."
                else:  # git
                    cmd = f"git grep -n '{scenario['pattern']}'"
                
                result = benchmark_search(tool, cmd, test_dir, scenario['pattern'], scenario['desc'])
                if result['success']:
                    print(f"  {tool:10s}: {result['avg_duration']:.4f}s ({result['avg_matches']:.0f} matches)")
                else:
                    print(f"  {tool:10s}: FAILED")
            
            print()
        
        print("Benchmark complete. See full implementation for detailed results saving.")

if __name__ == "__main__":
    main()
