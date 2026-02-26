import { chromium } from 'playwright';
import ollama from 'ollama'; 
import fs from 'fs';
import path from 'path';

async function generateProductWithOllama() {
    console.log("Ollama is generating content... 🧠");
    const prompt = `Return ONLY a JSON object for a Daraz shoe listing:
    {
      "title": "Professional title following [Brand] + [Model] + [Feature] + [Color]",
      "description": "3 sentence professional marketing description",
      "highlights": ["feature 1", "feature 2", "feature 3"],
      "price": "3500",
      "weight": "0.5",
      "dimensions": {"length": "25", "width": "15", "height": "10"}
    }`;

    const response = await ollama.generate({
        model: 'llama3.2', 
        prompt: prompt,
        format: 'json',
        stream: false
    });
    return JSON.parse(response.response);
}

(async () => {
    const browser = await chromium.launch({ headless: false, slowMo: 100 });
    const context = await browser.newContext({ storageState: 'daraz-session.json' });
    const page = await context.newPage();

    try {
        const addProductUrl = 'https://sellercenter.daraz.pk/apps/product/publish?spm=Seller_PK.17752401.navi_left_sidebar.droot_normal_product_addproducts3.2b7b2a974HPEvW';
        await page.goto(addProductUrl, { waitUntil: 'networkidle' });

        const product = await generateProductWithOllama();

        // 1. Basic Info
        await page.fill('input[placeholder*="Nikon Coolpix"]', product.title);

        // 2. Mandatory Brand
        await page.click('text=Please select Brand');
        await page.type('input[placeholder="Search brand"]', 'No Brand');
        await page.click('text=No Brand');

        // 3. Shipping & Warranty
        // Fills the weight (kg) and the required 3D dimensions (cm)
        await page.fill('input[placeholder*="weight"]', product.weight);
        await page.fill('input[placeholder*="length"]', product.dimensions.length);
        await page.fill('input[placeholder*="width"]', product.dimensions.width);
        await page.fill('input[placeholder*="height"]', product.dimensions.height);

        // 4. Warranty (Standard fallback for automation)
        await page.click('text=Warranty Type');
        await page.click('text=No Warranty');

        console.log("Form fully completed with shipping data ✅");
        await page.pause(); 

    } catch (error) {
        console.error("Execution failed:", error);
        await page.pause();
    }
})();