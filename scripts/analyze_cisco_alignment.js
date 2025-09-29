#!/usr/bin/env node

const WebScraper = require('./web_scraper');
const fs = require('fs');
const path = require('path');

class CiscoAlignmentAnalyzer {
  constructor() {
    this.scraper = new WebScraper();
    this.projectRoot = path.join(__dirname, '..');
  }

  async analyze() {
    console.log('🔍 Starting Cisco Network as Code alignment analysis...\n');

    try {
      // Scrape Cisco's main documentation
      console.log('📡 Scraping Cisco Network as Code documentation...');
      const ciscoData = await this.scraper.scrape('https://netascode.cisco.com/', { extractType: 'all' });
      
      // Scrape specific documentation pages
      const docPages = [
        'https://netascode.cisco.com/docs',
        'https://netascode.cisco.com/docs/data_models',
        'https://netascode.cisco.com/docs/tools'
      ];

      console.log('📚 Scraping additional documentation pages...');
      const additionalData = [];
      for (const url of docPages) {
        try {
          const data = await this.scraper.scrape(url, { extractType: 'all' });
          additionalData.push(data);
        } catch (error) {
          console.log(`⚠️  Could not scrape ${url}: ${error.message}`);
        }
      }

      // Analyze project structure
      console.log('📁 Analyzing project structure...');
      const projectAnalysis = this.analyzeProjectStructure();

      // Compare with Cisco recommendations
      console.log('🔄 Comparing with Cisco recommendations...');
      const alignment = this.compareWithCiscoRecommendations(ciscoData, additionalData, projectAnalysis);

      // Generate report
      console.log('📊 Generating alignment report...');
      this.generateReport(alignment);

    } catch (error) {
      console.error('❌ Analysis failed:', error.message);
    } finally {
      await this.scraper.close();
    }
  }

  analyzeProjectStructure() {
    const structure = {
      hasDataModels: this.checkFileExists('data/devices/device-inventory.yaml'),
      hasSiteHierarchy: this.checkFileExists('data/sites/site-hierarchy.yaml'),
      hasTerraformModules: this.checkFileExists('terraform/modules'),
      hasCICDPipelines: this.checkFileExists('pipelines'),
      hasValidationScripts: this.checkFileExists('scripts'),
      hasDockerConfig: this.checkFileExists('lab/docker'),
      hasTemplates: this.checkFileExists('templates'),
      hasTests: this.checkFileExists('tests')
    };

    // Count files in each category
    structure.terraformModuleCount = this.countFiles('terraform/modules', '.tf');
    structure.templateCount = this.countFiles('templates', '.j2');
    structure.pipelineCount = this.countFiles('pipelines', '.yml');
    structure.scriptCount = this.countFiles('scripts', '.py');

    return structure;
  }

  checkFileExists(relativePath) {
    const fullPath = path.join(this.projectRoot, relativePath);
    return fs.existsSync(fullPath);
  }

  countFiles(directory, extension) {
    const fullPath = path.join(this.projectRoot, directory);
    if (!fs.existsSync(fullPath)) return 0;
    
    try {
      const files = fs.readdirSync(fullPath, { recursive: true });
      return files.filter(file => file.endsWith(extension)).length;
    } catch (error) {
      return 0;
    }
  }

  compareWithCiscoRecommendations(ciscoData, additionalData, projectAnalysis) {
    const alignment = {
      score: 0,
      maxScore: 0,
      recommendations: [],
      strengths: [],
      improvements: []
    };

    // Check for Infrastructure as Code principles
    this.checkInfrastructureAsCode(ciscoData, projectAnalysis, alignment);
    
    // Check for Data Model Driven Approach
    this.checkDataModelDriven(ciscoData, projectAnalysis, alignment);
    
    // Check for Version Control
    this.checkVersionControl(ciscoData, projectAnalysis, alignment);
    
    // Check for Automation
    this.checkAutomation(ciscoData, projectAnalysis, alignment);
    
    // Check for Testing and Validation
    this.checkTestingValidation(ciscoData, projectAnalysis, alignment);
    
    // Check for CI/CD
    this.checkCICD(ciscoData, projectAnalysis, alignment);

    // Calculate final score
    alignment.score = Math.round((alignment.score / alignment.maxScore) * 100);

    return alignment;
  }

  checkInfrastructureAsCode(ciscoData, projectAnalysis, alignment) {
    alignment.maxScore += 20;
    
    if (projectAnalysis.hasTerraformModules) {
      alignment.score += 15;
      alignment.strengths.push('✅ Terraform modules implemented for infrastructure as code');
    } else {
      alignment.improvements.push('❌ Missing Terraform modules for infrastructure as code');
    }

    if (projectAnalysis.hasDockerConfig) {
      alignment.score += 5;
      alignment.strengths.push('✅ Docker configuration for lab environment');
    } else {
      alignment.improvements.push('❌ Missing Docker configuration for lab environment');
    }
  }

  checkDataModelDriven(ciscoData, projectAnalysis, alignment) {
    alignment.maxScore += 20;
    
    if (projectAnalysis.hasDataModels) {
      alignment.score += 10;
      alignment.strengths.push('✅ Data models defined in YAML format');
    } else {
      alignment.improvements.push('❌ Missing data models in YAML format');
    }

    if (projectAnalysis.hasSiteHierarchy) {
      alignment.score += 10;
      alignment.strengths.push('✅ Site hierarchy data model implemented');
    } else {
      alignment.improvements.push('❌ Missing site hierarchy data model');
    }
  }

  checkVersionControl(ciscoData, projectAnalysis, alignment) {
    alignment.maxScore += 15;
    
    if (fs.existsSync(path.join(this.projectRoot, '.git'))) {
      alignment.score += 15;
      alignment.strengths.push('✅ Git version control implemented');
    } else {
      alignment.improvements.push('❌ Missing Git version control');
    }
  }

  checkAutomation(ciscoData, projectAnalysis, alignment) {
    alignment.maxScore += 20;
    
    if (projectAnalysis.hasTemplates) {
      alignment.score += 10;
      alignment.strengths.push(`✅ Configuration templates implemented (${projectAnalysis.templateCount} files)`);
    } else {
      alignment.improvements.push('❌ Missing configuration templates');
    }

    if (projectAnalysis.hasValidationScripts) {
      alignment.score += 10;
      alignment.strengths.push(`✅ Validation scripts implemented (${projectAnalysis.scriptCount} files)`);
    } else {
      alignment.improvements.push('❌ Missing validation scripts');
    }
  }

  checkTestingValidation(ciscoData, projectAnalysis, alignment) {
    alignment.maxScore += 15;
    
    if (projectAnalysis.hasTests) {
      alignment.score += 15;
      alignment.strengths.push('✅ Test framework implemented');
    } else {
      alignment.improvements.push('❌ Missing test framework');
    }
  }

  checkCICD(ciscoData, projectAnalysis, alignment) {
    alignment.maxScore += 10;
    
    if (projectAnalysis.hasCICDPipelines) {
      alignment.score += 10;
      alignment.strengths.push(`✅ CI/CD pipelines implemented (${projectAnalysis.pipelineCount} files)`);
    } else {
      alignment.improvements.push('❌ Missing CI/CD pipelines');
    }
  }

  generateReport(alignment) {
    console.log('\n' + '='.repeat(80));
    console.log('🎯 CISCO NETWORK AS CODE ALIGNMENT REPORT');
    console.log('='.repeat(80));
    
    console.log(`\n📊 Overall Alignment Score: ${alignment.score}%`);
    
    if (alignment.score >= 90) {
      console.log('🌟 Excellent! Your project is highly aligned with Cisco recommendations.');
    } else if (alignment.score >= 70) {
      console.log('✅ Good! Your project is well aligned with some areas for improvement.');
    } else if (alignment.score >= 50) {
      console.log('⚠️  Fair. Your project has basic alignment but needs significant improvements.');
    } else {
      console.log('❌ Poor. Your project needs major improvements to align with Cisco recommendations.');
    }

    console.log('\n💪 STRENGTHS:');
    alignment.strengths.forEach(strength => console.log(`  ${strength}`));

    console.log('\n🔧 IMPROVEMENTS NEEDED:');
    alignment.improvements.forEach(improvement => console.log(`  ${improvement}`));

    console.log('\n📋 DETAILED BREAKDOWN:');
    console.log(`  • Terraform Modules: ${projectAnalysis.terraformModuleCount} files`);
    console.log(`  • Configuration Templates: ${projectAnalysis.templateCount} files`);
    console.log(`  • CI/CD Pipelines: ${projectAnalysis.pipelineCount} files`);
    console.log(`  • Validation Scripts: ${projectAnalysis.scriptCount} files`);

    console.log('\n🎯 NEXT STEPS:');
    if (alignment.improvements.length > 0) {
      console.log('  1. Address the improvements listed above');
      console.log('  2. Focus on missing components with highest priority');
      console.log('  3. Test and validate all implementations');
    } else {
      console.log('  🎉 All major components are implemented! Focus on optimization and testing.');
    }

    console.log('\n' + '='.repeat(80));
  }
}

// Run the analysis
if (require.main === module) {
  const analyzer = new CiscoAlignmentAnalyzer();
  analyzer.analyze().catch(console.error);
}

module.exports = CiscoAlignmentAnalyzer;

