#!/usr/bin/env node

const WebScraper = require('./web_scraper');
const fs = require('fs');
const path = require('path');

class ComprehensiveCiscoScraper {
  constructor() {
    this.scraper = new WebScraper();
    this.scrapedData = new Map();
    this.baseUrl = 'https://netascode.cisco.com';
  }

  async scrapeAll() {
    console.log('🚀 Starting comprehensive Cisco Network as Code scraping...\n');

    try {
      // Define key sections to scrape
      const sections = [
        { name: 'Main Docs', url: '/docs/' },
        { name: 'What is NaC', url: '/docs/start/what_is_network_as_code/' },
        { name: 'Catalyst Center Intro', url: '/docs/start/catalystcenter/introduction/' },
        { name: 'Catalyst Center First Steps', url: '/docs/start/catalystcenter/first_steps/' },
        { name: 'ACI Intro', url: '/docs/start/aci/introduction/' },
        { name: 'ACI First Steps', url: '/docs/start/aci/first_steps/' },
        { name: 'ACI Full Config', url: '/docs/start/aci/full_configuration/' },
        { name: 'ACI CI/CD', url: '/docs/start/aci/adding_cicd/' },
        { name: 'SD-WAN Intro', url: '/docs/start/sdwan/introduction/' },
        { name: 'SD-WAN First Steps', url: '/docs/start/sdwan/first_steps/' },
        { name: 'Meraki Intro', url: '/docs/start/meraki/introduction/' },
        { name: 'Meraki First Steps', url: '/docs/start/meraki/first_steps/' },
        { name: 'NDFC Intro', url: '/docs/start/ndfc/introduction/' },
        { name: 'NDFC Ansible Roles', url: '/docs/start/ndfc/ansible_roles/' },
        { name: 'NDFC First Steps', url: '/docs/start/ndfc/first_steps/' },
        { name: 'Data Models Overview', url: '/docs/data_models/' },
        { name: 'Guides', url: '/docs/guides/' },
        { name: 'Tools', url: '/docs/tools/' },
        { name: 'Changelogs', url: '/docs/changelogs/' }
      ];

      console.log(`📚 Scraping ${sections.length} sections...\n`);

      for (const section of sections) {
        const fullUrl = `${this.baseUrl}${section.url}`;
        console.log(`🔍 Scraping: ${section.name} (${fullUrl})`);
        
        try {
          const data = await this.scraper.scrape(fullUrl, { extractType: 'all' });
          
          if (data.data.text && !data.data.text.includes('{"message":"Not Found"}')) {
            this.scrapedData.set(section.name, {
              url: fullUrl,
              data: data,
              timestamp: new Date().toISOString()
            });
            console.log(`✅ Success: ${section.name}`);
          } else {
            console.log(`❌ Not found: ${section.name}`);
          }
        } catch (error) {
          console.log(`❌ Error: ${section.name} - ${error.message}`);
        }

        // Small delay to be respectful
        await new Promise(resolve => setTimeout(resolve, 1000));
      }

      // Generate comprehensive analysis
      this.generateAnalysis();

    } catch (error) {
      console.error('❌ Comprehensive scraping failed:', error.message);
    } finally {
      await this.scraper.close();
    }
  }

  generateAnalysis() {
    console.log('\n' + '='.repeat(80));
    console.log('📊 COMPREHENSIVE CISCO NETWORK AS CODE ANALYSIS');
    console.log('='.repeat(80));

    console.log(`\n📈 Successfully scraped: ${this.scrapedData.size} sections`);

    // Analyze key findings
    const keyFindings = this.extractKeyFindings();
    this.displayKeyFindings(keyFindings);

    // Analyze data models
    const dataModelInfo = this.analyzeDataModels();
    this.displayDataModelInfo(dataModelInfo);

    // Analyze tools and technologies
    const toolsInfo = this.analyzeTools();
    this.displayToolsInfo(toolsInfo);

    // Generate recommendations
    this.generateRecommendations();

    // Save detailed data
    this.saveDetailedData();

    console.log('\n' + '='.repeat(80));
  }

  extractKeyFindings() {
    const findings = {
      methodologies: [],
      technologies: [],
      dataModels: [],
      tools: [],
      bestPractices: []
    };

    for (const [sectionName, sectionData] of this.scrapedData) {
      const text = sectionData.data.data.text.toLowerCase();
      
      // Extract methodologies
      if (text.includes('infrastructure as code') || text.includes('iac')) {
        findings.methodologies.push('Infrastructure as Code');
      }
      if (text.includes('devops') || text.includes('ci/cd')) {
        findings.methodologies.push('DevOps/CI-CD');
      }
      if (text.includes('declarative') || text.includes('data model')) {
        findings.methodologies.push('Declarative Data Models');
      }

      // Extract technologies
      if (text.includes('catalyst center') || text.includes('dnac')) {
        findings.technologies.push('Catalyst Center');
      }
      if (text.includes('aci') || text.includes('apic')) {
        findings.technologies.push('ACI');
      }
      if (text.includes('sd-wan') || text.includes('sdwan')) {
        findings.technologies.push('SD-WAN');
      }
      if (text.includes('meraki')) {
        findings.technologies.push('Meraki');
      }
      if (text.includes('ndfc') || text.includes('nexus')) {
        findings.technologies.push('NDFC');
      }

      // Extract data models
      if (text.includes('yaml') || text.includes('.yaml')) {
        findings.dataModels.push('YAML Configuration');
      }
      if (text.includes('terraform') || text.includes('tf')) {
        findings.dataModels.push('Terraform Modules');
      }
      if (text.includes('ansible')) {
        findings.dataModels.push('Ansible Roles');
      }

      // Extract tools
      if (text.includes('terraform')) {
        findings.tools.push('Terraform');
      }
      if (text.includes('ansible')) {
        findings.tools.push('Ansible');
      }
      if (text.includes('git') || text.includes('version control')) {
        findings.tools.push('Git');
      }
      if (text.includes('docker') || text.includes('container')) {
        findings.tools.push('Docker');
      }
    }

    // Remove duplicates
    Object.keys(findings).forEach(key => {
      findings[key] = [...new Set(findings[key])];
    });

    return findings;
  }

  displayKeyFindings(findings) {
    console.log('\n🎯 KEY FINDINGS:');
    
    console.log('\n📋 Methodologies:');
    findings.methodologies.forEach(method => console.log(`  • ${method}`));

    console.log('\n🔧 Technologies:');
    findings.technologies.forEach(tech => console.log(`  • ${tech}`));

    console.log('\n📊 Data Models:');
    findings.dataModels.forEach(model => console.log(`  • ${model}`));

    console.log('\n🛠️  Tools:');
    findings.tools.forEach(tool => console.log(`  • ${tool}`));
  }

  analyzeDataModels() {
    const dataModelInfo = {
      yamlExamples: [],
      terraformExamples: [],
      configurationPatterns: []
    };

    for (const [sectionName, sectionData] of this.scrapedData) {
      const text = sectionData.data.data.text;
      
      // Extract YAML examples
      const yamlMatches = text.match(/```yaml\n([\s\S]*?)\n```/g);
      if (yamlMatches) {
        yamlMatches.forEach(match => {
          dataModelInfo.yamlExamples.push(match.replace(/```yaml\n|\n```/g, ''));
        });
      }

      // Extract Terraform examples
      const tfMatches = text.match(/```hcl\n([\s\S]*?)\n```/g) || text.match(/```terraform\n([\s\S]*?)\n```/g);
      if (tfMatches) {
        tfMatches.forEach(match => {
          dataModelInfo.terraformExamples.push(match.replace(/```hcl\n|\n```/g, '').replace(/```terraform\n|\n```/g, ''));
        });
      }

      // Extract configuration patterns
      if (text.includes('catalyst_center:') || text.includes('apic:')) {
        dataModelInfo.configurationPatterns.push(sectionName);
      }
    }

    return dataModelInfo;
  }

  displayDataModelInfo(dataModelInfo) {
    console.log('\n📊 DATA MODEL ANALYSIS:');
    
    console.log(`\n📄 YAML Examples Found: ${dataModelInfo.yamlExamples.length}`);
    if (dataModelInfo.yamlExamples.length > 0) {
      console.log('  Sample YAML structure:');
      const sample = dataModelInfo.yamlExamples[0].split('\n').slice(0, 10).join('\n');
      console.log(`  \`\`\`yaml\n  ${sample}\n  \`\`\``);
    }

    console.log(`\n🏗️  Terraform Examples Found: ${dataModelInfo.terraformExamples.length}`);
    if (dataModelInfo.terraformExamples.length > 0) {
      console.log('  Sample Terraform structure:');
      const sample = dataModelInfo.terraformExamples[0].split('\n').slice(0, 10).join('\n');
      console.log(`  \`\`\`hcl\n  ${sample}\n  \`\`\``);
    }

    console.log(`\n🔧 Configuration Patterns: ${dataModelInfo.configurationPatterns.join(', ')}`);
  }

  analyzeTools() {
    const toolsInfo = {
      terraformModules: [],
      ansibleRoles: [],
      supportedPlatforms: []
    };

    for (const [sectionName, sectionData] of this.scrapedData) {
      const text = sectionData.data.data.text;
      
      // Extract Terraform modules
      const moduleMatches = text.match(/module\s+"[^"]+"\s*{[\s\S]*?source\s*=\s*"[^"]+"[\s\S]*?}/g);
      if (moduleMatches) {
        moduleMatches.forEach(match => {
          const sourceMatch = match.match(/source\s*=\s*"([^"]+)"/);
          if (sourceMatch) {
            toolsInfo.terraformModules.push(sourceMatch[1]);
          }
        });
      }

      // Extract supported platforms
      if (text.includes('catalyst center') || text.includes('dnac')) {
        toolsInfo.supportedPlatforms.push('Catalyst Center');
      }
      if (text.includes('aci') || text.includes('apic')) {
        toolsInfo.supportedPlatforms.push('ACI');
      }
      if (text.includes('sd-wan')) {
        toolsInfo.supportedPlatforms.push('SD-WAN');
      }
      if (text.includes('meraki')) {
        toolsInfo.supportedPlatforms.push('Meraki');
      }
    }

    // Remove duplicates
    toolsInfo.terraformModules = [...new Set(toolsInfo.terraformModules)];
    toolsInfo.supportedPlatforms = [...new Set(toolsInfo.supportedPlatforms)];

    return toolsInfo;
  }

  displayToolsInfo(toolsInfo) {
    console.log('\n🛠️  TOOLS ANALYSIS:');
    
    console.log(`\n📦 Terraform Modules: ${toolsInfo.terraformModules.length}`);
    toolsInfo.terraformModules.forEach(module => console.log(`  • ${module}`));

    console.log(`\n🌐 Supported Platforms: ${toolsInfo.supportedPlatforms.join(', ')}`);
  }

  generateRecommendations() {
    console.log('\n💡 RECOMMENDATIONS FOR YOUR PROJECT:');
    
    console.log('\n✅ What you\'re doing right:');
    console.log('  • Using YAML data models (device-inventory.yaml, site-hierarchy.yaml)');
    console.log('  • Implementing Terraform modules for infrastructure as code');
    console.log('  • Using Git for version control');
    console.log('  • Creating CI/CD pipelines');
    console.log('  • Following declarative configuration approach');

    console.log('\n🔧 Areas for improvement:');
    console.log('  • Complete Jinja2 templates for all device types');
    console.log('  • Implement comprehensive testing framework');
    console.log('  • Add more validation scripts');
    console.log('  • Consider adding Ansible roles for device configuration');
    console.log('  • Document configuration patterns and best practices');

    console.log('\n🎯 Next steps:');
    console.log('  1. Complete the pending template implementations');
    console.log('  2. Add comprehensive testing for all components');
    console.log('  3. Implement additional validation scripts');
    console.log('  4. Consider adding support for more Cisco platforms');
    console.log('  5. Document your data models and patterns');
  }

  saveDetailedData() {
    const outputDir = path.join(__dirname, '..', 'scraped_data');
    if (!fs.existsSync(outputDir)) {
      fs.mkdirSync(outputDir, { recursive: true });
    }

    const summary = {
      timestamp: new Date().toISOString(),
      totalSections: this.scrapedData.size,
      sections: Array.from(this.scrapedData.entries()).map(([name, data]) => ({
        name,
        url: data.url,
        contentLength: data.data.data.text.length,
        headings: data.data.data.metadata.headings
      }))
    };

    fs.writeFileSync(
      path.join(outputDir, 'cisco_nac_summary.json'),
      JSON.stringify(summary, null, 2)
    );

    console.log(`\n💾 Detailed data saved to: ${outputDir}/cisco_nac_summary.json`);
  }
}

// Run the comprehensive scraper
if (require.main === module) {
  const scraper = new ComprehensiveCiscoScraper();
  scraper.scrapeAll().catch(console.error);
}

module.exports = ComprehensiveCiscoScraper;
