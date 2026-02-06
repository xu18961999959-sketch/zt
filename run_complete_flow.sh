#!/bin/bash
# 小红书自动化发布 - 完整流程脚本
# 用法: ./run_complete_flow.sh

set -e  # 遇到错误立即退出

# 进入工作目录
cd "/Users/xusheng/Desktop/视频素材/课程/智能体/00 skill/0107 小红书"

echo "=================================================="
echo "  小红书自动化发布流程"
echo "=================================================="
echo ""

# 步骤1：随机选择笔记
echo "📝 步骤1：随机选择笔记并生成提示词"
echo "--------------------------------------------------"
python3 auto_publish_xhs.py | tee /tmp/xhs_note_selection.log

# 从日志中提取笔记ID
NOTE_ID=$(grep "✅ 随机选择笔记:" /tmp/xhs_note_selection.log | awk '{print $NF}')

if [ -z "$NOTE_ID" ]; then
    echo "❌ 错误：无法获取笔记ID"
    exit 1
fi

echo ""
echo "选择的笔记ID: $NOTE_ID"
echo ""

# 步骤2：生成图片
echo "🎨 步骤2：生成9张配图"
echo "--------------------------------------------------"
python3 generate_images_allapi.py $NOTE_ID

# 检查生成结果
if [ $? -ne 0 ]; then
    echo ""
    echo "⚠️  部分图片生成失败，正在重试..."
    python3 generate_images_allapi.py $NOTE_ID
fi

echo ""

# 步骤3：上传到飞书
echo "📤 步骤3：上传到飞书表格"
echo "--------------------------------------------------"
python3 upload_to_feishu.py --note_id $NOTE_ID

echo ""
echo "=================================================="
echo "  ✅ 全部完成！"
echo "=================================================="
echo ""
echo "笔记ID: $NOTE_ID"
echo "查看飞书表格以确认上传结果"
echo ""
