const puppeteer = require('puppeteer');
const fs = require('fs');
const path = require('path');

(async () => {
    const outputDir = path.join(__dirname, 'output_images');
    if (!fs.existsSync(outputDir)) {
        fs.mkdirSync(outputDir);
    }

    const browser = await puppeteer.launch({
        headless: "new",
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    });
    const page = await browser.newPage();

    // Set viewport to a large enough size
    await page.setViewport({ width: 1000, height: 2000, deviceScaleFactor: 2 });

    const htmlPath = 'file://' + path.join(__dirname, 'generated_card.html');
    console.log(`Loading ${htmlPath}...`);
    await page.goto(htmlPath, { waitUntil: 'networkidle0' });

    // Select all cards including cover
    const elements = await page.$$('.cover, .card');
    console.log(`Found ${elements.length} cards.`);

    if (elements.length === 0) {
        console.error("No .cover or .card elements found!");
        await browser.close();
        process.exit(1);
    }

    for (let i = 0; i < elements.length; i++) {
        const element = elements[i];
        const screenshotPath = path.join(outputDir, `p${i + 1}.png`);
        console.log(`Saving ${screenshotPath}...`);
        await element.screenshot({ path: screenshotPath });
    }

    console.log("All screenshots saved.");
    await browser.close();
})();
