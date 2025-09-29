#!/usr/bin/env node

const puppeteer = require('puppeteer');

class WebScraper {
  constructor() {
    this.browser = null;
  }

  async init() {
    if (!this.browser) {
      this.browser = await puppeteer.launch({
        headless: "new",
        executablePath: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        args: [
          '--no-sandbox', 
          '--disable-setuid-sandbox', 
          '--disable-dev-shm-usage',
          '--disable-gpu',
          '--disable-web-security',
          '--disable-features=VizDisplayCompositor'
        ],
        protocolTimeout: 120000
      });
    }
  }

  async scrape(url, options = {}) {
    await this.init();
    const page = await this.browser.newPage();
    
    try {
      console.log(`🔍 Scraping: ${url}`);
      
      // Set timeouts
      page.setDefaultTimeout(60000);
      page.setDefaultNavigationTimeout(60000);
      
      await page.goto(url, { 
        waitUntil: 'domcontentloaded',
        timeout: 60000 
      });
      
      // Wait for dynamic content
      await new Promise(resolve => setTimeout(resolve, 3000));
      
      const result = {
        url: url,
        timestamp: new Date().toISOString(),
        data: {}
      };

      // Extract text content
      if (options.extractType === 'text' || options.extractType === 'all') {
        result.data.text = await page.evaluate(() => {
          return document.body.innerText;
        });
      }

      // Extract data models
      if (options.extractType === 'data_models' || options.extractType === 'all') {
        result.data.dataModels = await page.evaluate(() => {
          const models = [];
          const headings = document.querySelectorAll('h1, h2, h3, h4, h5, h6');
          headings.forEach(heading => {
            const text = heading.textContent?.trim();
            if (text && (
              text.toLowerCase().includes('model') || 
              text.toLowerCase().includes('schema') ||
              text.toLowerCase().includes('data') ||
              text.toLowerCase().includes('yaml') ||
              text.toLowerCase().includes('json') ||
              text.toLowerCase().includes('configuration')
            )) {
              models.push({
                title: text,
                level: heading.tagName,
                content: heading.nextElementSibling?.textContent?.trim() || ''
              });
            }
          });
          return models;
        });
      }

      // Extract page metadata
      result.data.metadata = await page.evaluate(() => {
        return {
          title: document.title,
          url: window.location.href,
          headings: Array.from(document.querySelectorAll('h1, h2, h3')).map(h => h.textContent?.trim()),
          links: Array.from(document.querySelectorAll('a[href]')).map(a => ({
            text: a.textContent?.trim(),
            href: a.getAttribute('href')
          })).filter(link => link.href && link.text).slice(0, 20)
        };
      });

      console.log(`✅ Successfully scraped ${url}`);
      return result;

    } catch (error) {
      console.error(`❌ Error scraping ${url}:`, error.message);
      throw error;
    } finally {
      await page.close();
    }
  }

  async close() {
    if (this.browser) {
      await this.browser.close();
      this.browser = null;
    }
  }
}

// CLI usage
if (require.main === module) {
  const scraper = new WebScraper();
  
  (async () => {
    try {
      const url = process.argv[2] || 'https://netascode.cisco.com/';
      const extractType = process.argv[3] || 'all';
      
      console.log(`🚀 Starting web scraper...`);
      const result = await scraper.scrape(url, { extractType });
      
      console.log('\n📊 Results:');
      console.log(JSON.stringify(result, null, 2));
      
    } catch (error) {
      console.error('❌ Scraping failed:', error.message);
      process.exit(1);
    } finally {
      await scraper.close();
    }
  })();
}

module.exports = WebScraper;
