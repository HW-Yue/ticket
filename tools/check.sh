#!/usr/bin/env bash
# 仓库根目录和任意子目录均可调用，CI 与本地执行同一套检查。
set -euo pipefail
cd "$(dirname "$0")/.."

echo "检查提交文件"
uv run --locked python -m tools.check_files

echo "检查代码规范和格式"
uvx ruff@0.17.8 check .
uvx ruff@0.17.8 format --check .

echo "检查前端 JavaScript 语法"
while IFS= read -r -d '' file; do
  if ! node --input-type=module --check < "$file"; then
    echo "语法错误 $file" >&2
    exit 1
  fi
done < <(find public -type f -name '*.js' -print0)

echo "运行单元测试和接口契约检查"
uv run --locked python -m unittest discover -v
