#!/bin/bash
# 小红书矩阵账号内容发布流程
# 包含：选择笔记 -> 生成提示词 -> 生成图片 -> 上传飞书

set -e

BASE_DIR="/Users/xusheng/Desktop/视频素材/课程/智能体/00 skill/0107 小红书"
cd "$BASE_DIR"

echo "=================================================="
echo "  矩阵账号内容发布流程"
echo "=================================================="
echo ""

# 1. 运行自动发布脚本，选择笔记并生成提示词
echo "📝 步骤1：选择笔记并生成提示词"
NOTE_ID=$(python3 auto_publish_matrix.py | tee /dev/tty | grep "✅ 选中笔记:" | awk '{print $NF}')

if [ -z "$NOTE_ID" ]; then
    echo "❌ 未能获取笔记ID，流程终止"
    exit 1
fi

echo ""
echo "👉 目标笔记ID: $NOTE_ID"
echo ""

# 2. 生成此笔记的图片
echo "🎨 步骤2：生成图片 (Matrix Style)"
python3 generate_images_allapi.py "$NOTE_ID"

if [ $? -ne 0 ]; then
    echo "⚠️ 图片生成可能未完全成功，尝试重试一次..."
    python3 generate_images_allapi.py "$NOTE_ID"
fi

echo ""

# 3. 上传到飞书
echo "📤 步骤3：上传到飞书"
python3 upload_to_feishu.py --note_id "$NOTE_ID"

echo ""
echo "✅ 流程结束"
