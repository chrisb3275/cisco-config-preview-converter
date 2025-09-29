#!/usr/bin/env node

const WebScraper = require('./web_scraper');

class CiscoPageDiscoverer {
  constructor() {
    this.scraper = new WebScraper();
    this.discoveredPages = new Set();
    this.catalystCenterPages = [];
  }

  async discover() {
    console.log('🔍 Discovering Cisco Network as Code pages...\n');

    try {
      // Start with the main data models page
      console.log('📡 Scraping main data models page...');
      const mainPage = await this.scraper.scrape('https://netascode.cisco.com/docs/data_models/', { extractType: 'all' });
      
      // Extract all links
      const links = mainPage.data.metadata.links;
      console.log(`Found ${links.length} links on the main page`);

      // Filter for data model related links
      const dataModelLinks = links.filter(link => 
        link.href.includes('/docs/data_models/') && 
        link.href !== '/docs/data_models/' &&
        !link.href.includes('#')
      );

      console.log(`\n📚 Found ${dataModelLinks.length} data model pages:`);
      dataModelLinks.forEach(link => {
        console.log(`  • ${link.text} -> ${link.href}`);
      });

      // Look for Catalyst Center related pages
      const catalystLinks = dataModelLinks.filter(link => 
        link.text.toLowerCase().includes('catalyst') ||
        link.href.toLowerCase().includes('catalyst')
      );

      console.log(`\n🎯 Catalyst Center related pages (${catalystLinks.length}):`);
      catalystLinks.forEach(link => {
        console.log(`  • ${link.text} -> ${link.href}`);
      });

      // Try to scrape each Catalyst Center page
      console.log('\n🔍 Attempting to scrape Catalyst Center pages...');
      for (const link of catalystLinks) {
        const fullUrl = `https://netascode.cisco.com${link.href}`;
        console.log(`\n📄 Scraping: ${fullUrl}`);
        
        try {
          const pageData = await this.scraper.scrape(fullUrl, { extractType: 'all' });
          
          if (pageData.data.text && !pageData.data.text.includes('{"message":"Not Found"}')) {
            console.log(`✅ Successfully scraped: ${link.text}`);
            this.catalystCenterPages.push({
              title: link.text,
              url: fullUrl,
              data: pageData
            });
          } else {
            console.log(`❌ Page not found or empty: ${link.text}`);
          }
        } catch (error) {
          console.log(`❌ Error scraping ${link.text}: ${error.message}`);
        }
      }

      // Also try some common Catalyst Center URL patterns
      const commonPatterns = [
        'https://netascode.cisco.com/docs/data_models/catalyst_center/',
        'https://netascode.cisco.com/docs/data_models/catalyst-center/',
        'https://netascode.cisco.com/docs/data_models/catalyst_center_new/',
        'https://netascode.cisco.com/docs/data_models/catalyst-center-new/',
        'https://netascode.cisco.com/docs/data_models/catalyst_center_new/overview/',
        'https://netascode.cisco.com/docs/data_models/catalyst_center_new/support_matrix/'
      ];

      console.log('\n🔍 Trying common Catalyst Center URL patterns...');
      for (const url of commonPatterns) {
        console.log(`\n📄 Trying: ${url}`);
        try {
          const pageData = await this.scraper.scrape(url, { extractType: 'all' });
          
          if (pageData.data.text && !pageData.data.text.includes('{"message":"Not Found"}')) {
            console.log(`✅ Found working page: ${url}`);
            this.catalystCenterPages.push({
              title: 'Catalyst Center (discovered)',
              url: url,
              data: pageData
            });
          } else {
            console.log(`❌ Page not found: ${url}`);
          }
        } catch (error) {
          console.log(`❌ Error: ${error.message}`);
        }
      }

      // Generate summary
      this.generateSummary();

    } catch (error) {
      console.error('❌ Discovery failed:', error.message);
    } finally {
      await this.scraper.close();
    }
  }

  generateSummary() {
    console.log('\n' + '='.repeat(80));
    console.log('📊 CISCO PAGE DISCOVERY SUMMARY');
    console.log('='.repeat(80));
    
    console.log(`\n🎯 Catalyst Center Pages Found: ${this.catalystCenterPages.length}`);
    
    if (this.catalystCenterPages.length > 0) {
      console.log('\n📄 Available Catalyst Center Pages:');
      this.catalystCenterPages.forEach((page, index) => {
        console.log(`\n${index + 1}. ${page.title}`);
        console.log(`   URL: ${page.url}`);
        console.log(`   Content Length: ${page.data.data.text ? page.data.data.text.length : 0} characters`);
        
        if (page.data.data.metadata && page.data.data.metadata.headings) {
          console.log(`   Headings: ${page.data.data.metadata.headings.slice(0, 5).join(', ')}${page.data.data.metadata.headings.length > 5 ? '...' : ''}`);
        }
      });
    } else {
      console.log('\n❌ No accessible Catalyst Center pages found');
      console.log('💡 The pages might be behind authentication or use dynamic loading');
    }

    console.log('\n🔧 Recommendations:');
    if (this.catalystCenterPages.length > 0) {
      console.log('  ✅ You can use the discovered pages for detailed analysis');
      console.log('  📝 Consider saving the page data for offline analysis');
    } else {
      console.log('  🔍 Try accessing the pages manually to find the correct URLs');
      console.log('  🔐 Check if authentication is required for some pages');
      console.log('  🌐 Consider using the main documentation pages that are accessible');
    }

    console.log('\n' + '='.repeat(80));
  }
}

// Run the discovery
if (require.main === module) {
  const discoverer = new CiscoPageDiscoverer();
  discoverer.discover().catch(console.error);
}

module.exports = CiscoPageDiscoverer;

