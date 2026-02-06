# HTML 输出模板

生成交互式HTML时，使用以下模板结构。将 `{{VARIANT_A_JSON}}`、`{{VARIANT_B_JSON}}`、`{{VARIANT_C_JSON}}` 替换为实际生成的JSON提示词，将 `{{COPY_SUMMARY}}` 替换为文案摘要。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>小红书封面生成器</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #fff5f5 0%, #fff0f6 50%, #f8f0ff 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        header {
            text-align: center;
            padding: 30px 0;
        }
        header h1 {
            font-size: 2.5rem;
            background: linear-gradient(135deg, #ff6b6b, #ee5a5a, #ff8787);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }
        .summary {
            background: white;
            padding: 15px 25px;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
            display: inline-block;
            max-width: 600px;
            color: #666;
            font-size: 0.95rem;
        }
        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 25px;
            margin-top: 25px;
        }
        .panel {
            background: white;
            border-radius: 16px;
            padding: 25px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        }
        .panel h2 {
            font-size: 1.2rem;
            color: #333;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }
        .tab {
            padding: 10px 20px;
            border: none;
            background: #f5f5f5;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.9rem;
            transition: all 0.3s;
        }
        .tab.active {
            background: linear-gradient(135deg, #ff6b6b, #ee5a5a);
            color: white;
        }
        .tab:hover:not(.active) {
            background: #eee;
        }
        .json-display {
            background: #1e1e1e;
            border-radius: 12px;
            padding: 20px;
            max-height: 500px;
            overflow-y: auto;
        }
        .json-display pre {
            color: #d4d4d4;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 0.85rem;
            line-height: 1.6;
            white-space: pre-wrap;
            word-break: break-word;
        }
        .json-key { color: #9cdcfe; }
        .json-string { color: #ce9178; }
        .json-number { color: #b5cea8; }
        .json-bracket { color: #ffd700; }
        .btn-row {
            display: flex;
            gap: 10px;
            margin-top: 15px;
        }
        .btn {
            flex: 1;
            padding: 12px 20px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.95rem;
            font-weight: 500;
            transition: all 0.3s;
        }
        .btn-copy {
            background: #f0f0f0;
            color: #333;
        }
        .btn-copy:hover { background: #e0e0e0; }
        .btn-generate {
            background: linear-gradient(135deg, #ff6b6b, #ee5a5a);
            color: white;
        }
        .btn-generate:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(238, 90, 90, 0.4);
        }
        .btn-generate:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        .input-group {
            margin-bottom: 20px;
        }
        .input-group label {
            display: block;
            font-size: 0.9rem;
            color: #666;
            margin-bottom: 8px;
        }
        .input-group input {
            width: 100%;
            padding: 12px 15px;
            border: 2px solid #eee;
            border-radius: 8px;
            font-size: 0.95rem;
            transition: border-color 0.3s;
        }
        .input-group input:focus {
            outline: none;
            border-color: #ff6b6b;
        }
        .preview-area {
            border: 2px dashed #ddd;
            border-radius: 12px;
            min-height: 400px;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-direction: column;
            gap: 15px;
            color: #999;
            margin-top: 20px;
            overflow: hidden;
            position: relative;
        }
        .preview-area.has-image {
            border-style: solid;
            border-color: #ff6b6b;
        }
        .preview-area img {
            max-width: 100%;
            max-height: 100%;
            object-fit: contain;
            border-radius: 8px;
        }
        .loading {
            display: none;
            flex-direction: column;
            align-items: center;
            gap: 15px;
        }
        .loading.active { display: flex; }
        .spinner {
            width: 50px;
            height: 50px;
            border: 4px solid #f0f0f0;
            border-top-color: #ff6b6b;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        .error-msg {
            background: #fff0f0;
            color: #d63031;
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
            display: none;
        }
        .error-msg.active { display: block; }
        .success-msg {
            background: #f0fff4;
            color: #00b894;
            padding: 15px;
            border-radius: 8px;
            margin-top: 15px;
            display: none;
        }
        .success-msg.active { display: block; }
        .download-btn {
            display: none;
            margin-top: 15px;
        }
        .download-btn.active { display: flex; }
        .instructions {
            margin-top: 25px;
            background: white;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        }
        .instructions-header {
            padding: 15px 25px;
            background: #f8f9fa;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .instructions-header h3 { font-size: 1rem; color: #333; }
        .instructions-content {
            padding: 0 25px;
            max-height: 0;
            overflow: hidden;
            transition: all 0.3s;
        }
        .instructions-content.active {
            padding: 25px;
            max-height: 500px;
        }
        .instructions-content ol {
            padding-left: 20px;
            color: #666;
            line-height: 1.8;
        }
        @media (max-width: 900px) {
            .main-content { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🎨 小红书封面生成器</h1>
            <div class="summary">{{COPY_SUMMARY}}</div>
        </header>

        <div class="main-content">
            <div class="panel">
                <h2>📝 提示词变体</h2>
                <div class="tabs">
                    <button class="tab active" data-variant="a">变体A · 风格升级</button>
                    <button class="tab" data-variant="b">变体B · 形式创新</button>
                    <button class="tab" data-variant="c">变体C · 情绪转换</button>
                </div>
                <div class="json-display">
                    <pre id="jsonContent"></pre>
                </div>
                <div class="btn-row">
                    <button class="btn btn-copy" onclick="copyPrompt()">📋 复制提示词</button>
                </div>
            </div>

            <div class="panel">
                <h2>🚀 生成图片</h2>
                <div class="input-group">
                    <label>Gemini API Key</label>
                    <input type="password" id="apiKey" value="AIzaSyAKKzGHjI3-weB8TqhyalCJO9JL9CfkpVE" placeholder="输入你的 API Key">
                </div>
                <button class="btn btn-generate" id="generateBtn" onclick="generateImage()">
                    ✨ 生成封面图片
                </button>
                <div class="error-msg" id="errorMsg"></div>
                <div class="success-msg" id="successMsg"></div>
                <div class="preview-area" id="previewArea">
                    <div class="loading" id="loading">
                        <div class="spinner"></div>
                        <span>AI 正在创作中...</span>
                    </div>
                    <span id="placeholder">图片预览区</span>
                </div>
                <div class="btn-row download-btn" id="downloadBtn">
                    <button class="btn btn-copy" onclick="downloadImage()">💾 下载图片</button>
                </div>
            </div>
        </div>

        <div class="instructions">
            <div class="instructions-header" onclick="toggleInstructions()">
                <h3>📖 使用说明</h3>
                <span id="toggleIcon">▼</span>
            </div>
            <div class="instructions-content" id="instructionsContent">
                <ol>
                    <li>左侧面板展示3个不同风格的提示词变体，点击Tab切换</li>
                    <li>可点击"复制提示词"手动粘贴到其他AI绘图工具使用</li>
                    <li>右侧输入你的Gemini API Key（已预填默认值）</li>
                    <li>点击"生成封面图片"，等待AI生成（约10-30秒）</li>
                    <li>生成完成后可直接下载图片</li>
                    <li>如果效果不满意，可切换其他变体重新生成</li>
                </ol>
            </div>
        </div>
    </div>

    <script>
        // 提示词数据
        const variants = {
            a: {{VARIANT_A_JSON}},
            b: {{VARIANT_B_JSON}},
            c: {{VARIANT_C_JSON}}
        };

        let currentVariant = 'a';
        let generatedImageData = null;

        // 语法高亮
        function syntaxHighlight(json) {
            const str = JSON.stringify(json, null, 2);
            return str.replace(/("(\\u[a-zA-Z0-9]{4}|\\[^u]|[^\\"])*"(\s*:)?|\b(true|false|null)\b|-?\d+(?:\.\d*)?(?:[eE][+\-]?\d+)?)/g, function (match) {
                let cls = 'json-number';
                if (/^"/.test(match)) {
                    if (/:$/.test(match)) {
                        cls = 'json-key';
                    } else {
                        cls = 'json-string';
                    }
                }
                return '<span class="' + cls + '">' + match + '</span>';
            }).replace(/[\{\}\[\]]/g, '<span class="json-bracket">$&</span>');
        }

        // 更新显示
        function updateDisplay() {
            document.getElementById('jsonContent').innerHTML = syntaxHighlight(variants[currentVariant]);
        }

        // Tab切换
        document.querySelectorAll('.tab').forEach(tab => {
            tab.addEventListener('click', function() {
                document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
                this.classList.add('active');
                currentVariant = this.dataset.variant;
                updateDisplay();
            });
        });

        // 复制提示词
        function copyPrompt() {
            const text = JSON.stringify(variants[currentVariant], null, 2);
            navigator.clipboard.writeText(text).then(() => {
                const btn = document.querySelector('.btn-copy');
                btn.textContent = '✅ 已复制';
                setTimeout(() => btn.textContent = '📋 复制提示词', 2000);
            });
        }

        // 将JSON转换为自然语言提示词
        function jsonToPrompt(json) {
            let prompt = `Create a ${json.画面规格.比例} image for Xiaohongshu (RED) social media platform.\n\n`;
            
            prompt += `Scene: ${json.场景描述.主体}. Environment: ${json.场景描述.环境}. `;
            if (json.场景描述.装饰) prompt += `Decorations: ${json.场景描述.装饰}. `;
            prompt += `Lighting: ${json.场景描述.光线}. Composition: ${json.场景描述.构图}.\n\n`;
            
            prompt += `Style: ${json.风格定义.整体风格}. Color palette: ${json.风格定义.色调.join(', ')}. `;
            prompt += `Texture: ${json.风格定义.质感}. Mood: ${json.风格定义.氛围}.\n\n`;
            
            if (json.文字设计 && json.文字设计.主标题) {
                prompt += `Text overlay at ${json.文字设计.主标题.位置}: "${json.文字设计.主标题.内容}" `;
                prompt += `in ${json.文字设计.主标题.字体} font, ${json.文字设计.主标题.颜色} color.\n`;
            }
            
            if (json.文字设计 && json.文字设计.副标题) {
                prompt += `Subtitle at ${json.文字设计.副标题.位置}: "${json.文字设计.副标题.内容}" in ${json.文字设计.副标题.字体}.\n`;
            }
            
            prompt += `\nTechnical: ${json.技术参数.镜头}, ${json.技术参数.景深}. High resolution, professional quality.`;
            prompt += `\n\nNegative prompt: ${json.负面提示.join(', ')}.`;
            
            return prompt;
        }

        // 生成图片
        async function generateImage() {
            const apiKey = document.getElementById('apiKey').value.trim();
            if (!apiKey) {
                showError('请输入 API Key');
                return;
            }

            const btn = document.getElementById('generateBtn');
            const loading = document.getElementById('loading');
            const placeholder = document.getElementById('placeholder');
            const previewArea = document.getElementById('previewArea');
            
            btn.disabled = true;
            loading.classList.add('active');
            placeholder.style.display = 'none';
            hideMessages();

            const prompt = jsonToPrompt(variants[currentVariant]);

            try {
                const response = await fetch(
                    `https://generativelanguage.googleapis.com/v1beta/models/imagen-3.0-generate-002:predict?key=${apiKey}`,
                    {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            instances: [{ prompt: prompt }],
                            parameters: {
                                sampleCount: 1,
                                aspectRatio: "3:4"
                            }
                        })
                    }
                );

                const data = await response.json();
                
                if (data.error) {
                    throw new Error(data.error.message || 'API 调用失败');
                }

                if (data.predictions && data.predictions[0] && data.predictions[0].bytesBase64Encoded) {
                    generatedImageData = data.predictions[0].bytesBase64Encoded;
                    const img = document.createElement('img');
                    img.src = `data:image/png;base64,${generatedImageData}`;
                    
                    previewArea.innerHTML = '';
                    previewArea.appendChild(img);
                    previewArea.classList.add('has-image');
                    
                    document.getElementById('downloadBtn').classList.add('active');
                    showSuccess('图片生成成功！');
                } else {
                    throw new Error('未能获取图片数据');
                }
            } catch (error) {
                showError(error.message);
                placeholder.style.display = 'block';
            } finally {
                btn.disabled = false;
                loading.classList.remove('active');
            }
        }

        // 下载图片
        function downloadImage() {
            if (!generatedImageData) return;
            const link = document.createElement('a');
            link.href = `data:image/png;base64,${generatedImageData}`;
            link.download = `xiaohongshu-cover-${Date.now()}.png`;
            link.click();
        }

        // 消息显示
        function showError(msg) {
            document.getElementById('errorMsg').textContent = '❌ ' + msg;
            document.getElementById('errorMsg').classList.add('active');
        }
        function showSuccess(msg) {
            document.getElementById('successMsg').textContent = '✅ ' + msg;
            document.getElementById('successMsg').classList.add('active');
        }
        function hideMessages() {
            document.getElementById('errorMsg').classList.remove('active');
            document.getElementById('successMsg').classList.remove('active');
        }

        // 说明折叠
        function toggleInstructions() {
            const content = document.getElementById('instructionsContent');
            const icon = document.getElementById('toggleIcon');
            content.classList.toggle('active');
            icon.textContent = content.classList.contains('active') ? '▲' : '▼';
        }

        // 初始化
        updateDisplay();
    </script>
</body>
</html>
```

## 使用说明

1. 将模板中的 `{{VARIANT_A_JSON}}`、`{{VARIANT_B_JSON}}`、`{{VARIANT_C_JSON}}` 替换为实际生成的JSON对象（不带引号，直接是JS对象字面量）
2. 将 `{{COPY_SUMMARY}}` 替换为文案的简短摘要（20-30字）
3. API Key 已预填，用户可修改使用自己的Key
4. JSON 会自动转换为英文提示词发送给 Gemini Imagen API
