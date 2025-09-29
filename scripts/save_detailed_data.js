#!/usr/bin/env node

const WebScraper = require('./web_scraper');
const fs = require('fs');
const path = require('path');

class DetailedDataSaver {
  constructor() {
    this.scraper = new WebScraper();
    this.baseUrl = 'https://netascode.cisco.com';
    this.outputDir = path.join(__dirname, '..', 'scraped_data', 'detailed');
  }

  async saveAllDetailedData() {
    console.log('💾 Saving detailed Cisco Network as Code data...\n');

    // Ensure output directory exists
    if (!fs.existsSync(this.outputDir)) {
      fs.mkdirSync(this.outputDir, { recursive: true });
    }

    try {
      // Define sections to save with detailed content
      const sections = [
        { name: 'main_docs', url: '/docs/', filename: 'main_documentation.json' },
        { name: 'what_is_nac', url: '/docs/start/what_is_network_as_code/', filename: 'what_is_network_as_code.json' },
        { name: 'catalyst_center_intro', url: '/docs/start/catalystcenter/introduction/', filename: 'catalyst_center_introduction.json' },
        { name: 'catalyst_center_first_steps', url: '/docs/start/catalystcenter/first_steps/', filename: 'catalyst_center_first_steps.json' },
        { name: 'aci_intro', url: '/docs/start/aci/introduction/', filename: 'aci_introduction.json' },
        { name: 'aci_first_steps', url: '/docs/start/aci/first_steps/', filename: 'aci_first_steps.json' },
        { name: 'aci_full_config', url: '/docs/start/aci/full_configuration/', filename: 'aci_full_configuration.json' },
        { name: 'aci_cicd', url: '/docs/start/aci/adding_cicd/', filename: 'aci_adding_cicd.json' },
        { name: 'sdwan_intro', url: '/docs/start/sdwan/introduction/', filename: 'sdwan_introduction.json' },
        { name: 'sdwan_first_steps', url: '/docs/start/sdwan/first_steps/', filename: 'sdwan_first_steps.json' },
        { name: 'meraki_intro', url: '/docs/start/meraki/introduction/', filename: 'meraki_introduction.json' },
        { name: 'meraki_first_steps', url: '/docs/start/meraki/first_steps/', filename: 'meraki_first_steps.json' },
        { name: 'ndfc_intro', url: '/docs/start/ndfc/introduction/', filename: 'ndfc_introduction.json' },
        { name: 'ndfc_ansible_roles', url: '/docs/start/ndfc/ansible_roles/', filename: 'ndfc_ansible_roles.json' },
        { name: 'ndfc_first_steps', url: '/docs/start/ndfc/first_steps/', filename: 'ndfc_first_steps.json' },
        { name: 'data_models_overview', url: '/docs/data_models/', filename: 'data_models_overview.json' },
        { name: 'guides', url: '/docs/guides/', filename: 'guides.json' },
        { name: 'tools', url: '/docs/tools/', filename: 'tools.json' },
        { name: 'changelogs', url: '/docs/changelogs/', filename: 'changelogs.json' }
      ];

      console.log(`📚 Saving detailed content for ${sections.length} sections...\n`);

      const savedFiles = [];

      for (const section of sections) {
        const fullUrl = `${this.baseUrl}${section.url}`;
        console.log(`💾 Saving: ${section.name} (${fullUrl})`);
        
        try {
          const data = await this.scraper.scrape(fullUrl, { extractType: 'all' });
          
          if (data.data.text && !data.data.text.includes('{"message":"Not Found"}')) {
            // Create detailed data structure
            const detailedData = {
              metadata: {
                name: section.name,
                url: fullUrl,
                originalUrl: section.url,
                scrapedAt: new Date().toISOString(),
                contentLength: data.data.text.length,
                headings: data.data.metadata.headings,
                links: data.data.metadata.links
              },
              content: {
                text: data.data.text,
                dataModels: data.data.dataModels || [],
                metadata: data.data.metadata
              },
              analysis: this.analyzeContent(data.data.text)
            };

            // Save to file
            const filePath = path.join(this.outputDir, section.filename);
            fs.writeFileSync(filePath, JSON.stringify(detailedData, null, 2));
            
            savedFiles.push({
              name: section.name,
              filename: section.filename,
              size: fs.statSync(filePath).size,
              contentLength: data.data.text.length
            });
            
            console.log(`✅ Saved: ${section.filename} (${fs.statSync(filePath).size} bytes)`);
          } else {
            console.log(`❌ No content found: ${section.name}`);
          }
        } catch (error) {
          console.log(`❌ Error saving ${section.name}: ${error.message}`);
        }

        // Small delay to be respectful
        await new Promise(resolve => setTimeout(resolve, 500));
      }

      // Create index file
      this.createIndexFile(savedFiles);

      // Create searchable content file
      this.createSearchableContent(savedFiles);

      console.log(`\n🎉 Successfully saved ${savedFiles.length} detailed files to: ${this.outputDir}`);

    } catch (error) {
      console.error('❌ Detailed data saving failed:', error.message);
    } finally {
      await this.scraper.close();
    }
  }

  analyzeContent(text) {
    const analysis = {
      hasYamlExamples: text.includes('```yaml') || text.includes('.yaml'),
      hasTerraformExamples: text.includes('```hcl') || text.includes('```terraform') || text.includes('module "'),
      hasCodeBlocks: (text.match(/```/g) || []).length / 2,
      hasConfigurationExamples: text.includes('catalyst_center:') || text.includes('apic:') || text.includes('sdwan:'),
      hasStepByStepInstructions: text.includes('Step ') && text.includes(':'),
      hasTerraformModules: text.includes('module "') || text.includes('source = "'),
      hasAnsibleContent: text.includes('ansible') || text.includes('playbook'),
      hasCICDContent: text.includes('ci/cd') || text.includes('pipeline') || text.includes('gitlab'),
      wordCount: text.split(/\s+/).length,
      lineCount: text.split('\n').length
    };

    return analysis;
  }

  createIndexFile(savedFiles) {
    const index = {
      generatedAt: new Date().toISOString(),
      totalFiles: savedFiles.length,
      totalSize: savedFiles.reduce((sum, file) => sum + file.size, 0),
      files: savedFiles.map(file => ({
        name: file.name,
        filename: file.filename,
        size: file.size,
        contentLength: file.contentLength,
        relativePath: `detailed/${file.filename}`
      }))
    };

    const indexPath = path.join(__dirname, '..', 'scraped_data', 'index.json');
    fs.writeFileSync(indexPath, JSON.stringify(index, null, 2));
    console.log(`📋 Created index file: ${indexPath}`);
  }

  createSearchableContent(savedFiles) {
    const searchableContent = {
      generatedAt: new Date().toISOString(),
      totalFiles: savedFiles.length,
      content: []
    };

    // Read each file and extract searchable content
    for (const file of savedFiles) {
      try {
        const filePath = path.join(this.outputDir, file.filename);
        const fileData = JSON.parse(fs.readFileSync(filePath, 'utf8'));
        
        searchableContent.content.push({
          name: file.name,
          filename: file.filename,
          url: fileData.metadata.url,
          headings: fileData.metadata.headings,
          text: fileData.content.text.substring(0, 1000) + '...', // First 1000 chars
          analysis: fileData.analysis
        });
      } catch (error) {
        console.log(`⚠️  Could not process ${file.filename} for searchable content`);
      }
    }

    const searchablePath = path.join(__dirname, '..', 'scraped_data', 'searchable_content.json');
    fs.writeFileSync(searchablePath, JSON.stringify(searchableContent, null, 2));
    console.log(`🔍 Created searchable content file: ${searchablePath}`);
  }
}

// Run the detailed data saver
if (require.main === module) {
  const saver = new DetailedDataSaver();
  saver.saveAllDetailedData().catch(console.error);
}

module.exports = DetailedDataSaver;
