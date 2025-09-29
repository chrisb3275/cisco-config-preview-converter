#!/usr/bin/env node

const fs = require('fs');
const path = require('path');

class CatalystCenterAlignmentAnalyzer {
  constructor() {
    this.dataDir = path.join(__dirname, '..', 'netascode_cisco_documentation_data');
    this.projectRoot = path.join(__dirname, '..');
    this.ciscoData = new Map();
    this.projectAnalysis = {};
    this.alignmentReport = {
      score: 0,
      maxScore: 0,
      strengths: [],
      improvements: [],
      recommendations: [],
      detailedAnalysis: {}
    };
  }

  async analyze() {
    console.log('🎯 Starting Catalyst Center Network as Code Alignment Analysis...\n');

    try {
      // Load Cisco documentation data
      await this.loadCiscoData();
      
      // Analyze current project structure
      this.analyzeProjectStructure();
      
      // Compare with Cisco best practices
      this.compareWithCiscoBestPractices();
      
      // Generate detailed recommendations
      this.generateDetailedRecommendations();
      
      // Create alignment report
      this.generateAlignmentReport();
      
      // Save analysis results
      this.saveAnalysisResults();

    } catch (error) {
      console.error('❌ Analysis failed:', error.message);
    }
  }

  async loadCiscoData() {
    console.log('📚 Loading Cisco Network as Code documentation data...');
    
    const detailedDir = path.join(this.dataDir, 'detailed');
    const files = fs.readdirSync(detailedDir);
    
    for (const file of files) {
      if (file.endsWith('.json')) {
        try {
          const filePath = path.join(detailedDir, file);
          const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));
          const name = file.replace('.json', '');
          this.ciscoData.set(name, data);
          console.log(`✅ Loaded: ${name}`);
        } catch (error) {
          console.log(`⚠️  Could not load ${file}: ${error.message}`);
        }
      }
    }
    
    console.log(`📊 Loaded ${this.ciscoData.size} documentation sections\n`);
  }

  analyzeProjectStructure() {
    console.log('🔍 Analyzing current project structure...');
    
    this.projectAnalysis = {
      // Data Models
      hasDeviceInventory: this.checkFileExists('data/devices/device-inventory.yaml'),
      hasSiteHierarchy: this.checkFileExists('data/sites/site-hierarchy.yaml'),
      hasNetworkSettings: this.checkFileExists('data/network_settings.yaml'),
      hasFabricConfig: this.checkFileExists('data/fabric.yaml'),
      hasTemplates: this.checkFileExists('data/templates.yaml'),
      
      // Terraform Modules
      hasCatalystCenterModule: this.checkFileExists('terraform/modules/catalyst-center'),
      hasISEModule: this.checkFileExists('terraform/modules/ise'),
      hasMainTerraform: this.checkFileExists('terraform/environments/lab/main.tf'),
      
      // Templates
      hasIOSXETemplates: this.checkFileExists('templates/ios-xe'),
      hasACITemplates: this.checkFileExists('templates/aci'),
      hasCatalystCenterTemplates: this.checkFileExists('templates/catalyst-center'),
      
      // CI/CD
      hasGitLabPipeline: this.checkFileExists('pipelines/gitlab-ci/.gitlab-ci.yml'),
      hasGitHubActions: this.checkFileExists('.github/workflows'),
      
      // Validation
      hasValidationScripts: this.checkFileExists('scripts'),
      hasTests: this.checkFileExists('tests'),
      
      // Lab Environment
      hasDockerConfig: this.checkFileExists('lab/docker/docker-compose.yml'),
      hasCMLConfig: this.checkFileExists('lab/cml'),
      
      // Documentation
      hasReadme: this.checkFileExists('README.md'),
      hasDeploymentGuide: this.checkFileExists('DEPLOYMENT_GUIDE.md'),
      
      // Count files
      terraformModuleCount: this.countFiles('terraform/modules', '.tf'),
      templateCount: this.countFiles('templates', '.j2'),
      scriptCount: this.countFiles('scripts', '.py'),
      testCount: this.countFiles('tests', '.py'),
      yamlFileCount: this.countFiles('data', '.yaml')
    };
    
    console.log('✅ Project structure analysis complete\n');
  }

  checkFileExists(relativePath) {
    const fullPath = path.join(this.projectRoot, relativePath);
    return fs.existsSync(fullPath);
  }

  countFiles(directory, extension) {
    const fullPath = path.join(this.projectRoot, directory);
    if (!fs.existsSync(fullPath)) return 0;
    
    try {
      const files = this.getAllFiles(fullPath);
      return files.filter(file => file.endsWith(extension)).length;
    } catch (error) {
      return 0;
    }
  }

  getAllFiles(dirPath, arrayOfFiles = []) {
    const files = fs.readdirSync(dirPath);
    
    files.forEach(file => {
      const fullPath = path.join(dirPath, file);
      if (fs.statSync(fullPath).isDirectory()) {
        arrayOfFiles = this.getAllFiles(fullPath, arrayOfFiles);
      } else {
        arrayOfFiles.push(fullPath);
      }
    });
    
    return arrayOfFiles;
  }

  compareWithCiscoBestPractices() {
    console.log('🔄 Comparing with Cisco best practices...');
    
    // Data Model Driven Approach
    this.checkDataModelDrivenApproach();
    
    // Terraform Module Structure
    this.checkTerraformModuleStructure();
    
    // Configuration Templates
    this.checkConfigurationTemplates();
    
    // CI/CD Implementation
    this.checkCICDImplementation();
    
    // Validation and Testing
    this.checkValidationAndTesting();
    
    // Documentation
    this.checkDocumentation();
    
    // Lab Environment
    this.checkLabEnvironment();
    
    console.log('✅ Best practices comparison complete\n');
  }

  checkDataModelDrivenApproach() {
    this.alignmentReport.maxScore += 25;
    
    // Check for YAML data models
    if (this.projectAnalysis.hasDeviceInventory && this.projectAnalysis.hasSiteHierarchy) {
      this.alignmentReport.score += 15;
      this.alignmentReport.strengths.push('✅ YAML data models implemented (device inventory, site hierarchy)');
    } else {
      this.alignmentReport.improvements.push('❌ Missing core YAML data models (device inventory, site hierarchy)');
    }
    
    // Check for additional data models
    const additionalModels = this.projectAnalysis.hasNetworkSettings + 
                           this.projectAnalysis.hasFabricConfig + 
                           this.projectAnalysis.hasTemplates;
    
    if (additionalModels >= 2) {
      this.alignmentReport.score += 10;
      this.alignmentReport.strengths.push('✅ Additional data models implemented (network settings, fabric, templates)');
    } else if (additionalModels >= 1) {
      this.alignmentReport.score += 5;
      this.alignmentReport.improvements.push('⚠️  Consider adding more data models (network settings, fabric, templates)');
    } else {
      this.alignmentReport.improvements.push('❌ Missing additional data models (network settings, fabric, templates)');
    }
  }

  checkTerraformModuleStructure() {
    this.alignmentReport.maxScore += 20;
    
    if (this.projectAnalysis.hasCatalystCenterModule) {
      this.alignmentReport.score += 10;
      this.alignmentReport.strengths.push('✅ Catalyst Center Terraform module implemented');
    } else {
      this.alignmentReport.improvements.push('❌ Missing Catalyst Center Terraform module');
    }
    
    if (this.projectAnalysis.hasISEModule) {
      this.alignmentReport.score += 5;
      this.alignmentReport.strengths.push('✅ ISE Terraform module implemented');
    } else {
      this.alignmentReport.improvements.push('⚠️  Consider adding ISE Terraform module for policy management');
    }
    
    if (this.projectAnalysis.terraformModuleCount >= 3) {
      this.alignmentReport.score += 5;
      this.alignmentReport.strengths.push(`✅ Multiple Terraform modules implemented (${this.projectAnalysis.terraformModuleCount} modules)`);
    } else {
      this.alignmentReport.improvements.push('⚠️  Consider implementing more Terraform modules for different components');
    }
  }

  checkConfigurationTemplates() {
    this.alignmentReport.maxScore += 15;
    
    if (this.projectAnalysis.hasIOSXETemplates || this.projectAnalysis.hasACITemplates || this.projectAnalysis.hasCatalystCenterTemplates) {
      this.alignmentReport.score += 10;
      this.alignmentReport.strengths.push('✅ Configuration templates implemented');
    } else {
      this.alignmentReport.improvements.push('❌ Missing configuration templates (Jinja2 templates)');
    }
    
    if (this.projectAnalysis.templateCount >= 5) {
      this.alignmentReport.score += 5;
      this.alignmentReport.strengths.push(`✅ Multiple templates implemented (${this.projectAnalysis.templateCount} templates)`);
    } else {
      this.alignmentReport.improvements.push('⚠️  Consider implementing more configuration templates');
    }
  }

  checkCICDImplementation() {
    this.alignmentReport.maxScore += 15;
    
    if (this.projectAnalysis.hasGitLabPipeline || this.projectAnalysis.hasGitHubActions) {
      this.alignmentReport.score += 15;
      this.alignmentReport.strengths.push('✅ CI/CD pipelines implemented');
    } else {
      this.alignmentReport.improvements.push('❌ Missing CI/CD pipelines');
    }
  }

  checkValidationAndTesting() {
    this.alignmentReport.maxScore += 15;
    
    if (this.projectAnalysis.hasValidationScripts) {
      this.alignmentReport.score += 10;
      this.alignmentReport.strengths.push(`✅ Validation scripts implemented (${this.projectAnalysis.scriptCount} scripts)`);
    } else {
      this.alignmentReport.improvements.push('❌ Missing validation scripts');
    }
    
    if (this.projectAnalysis.hasTests) {
      this.alignmentReport.score += 5;
      this.alignmentReport.strengths.push(`✅ Test framework implemented (${this.projectAnalysis.testCount} tests)`);
    } else {
      this.alignmentReport.improvements.push('❌ Missing test framework');
    }
  }

  checkDocumentation() {
    this.alignmentReport.maxScore += 5;
    
    if (this.projectAnalysis.hasReadme && this.projectAnalysis.hasDeploymentGuide) {
      this.alignmentReport.score += 5;
      this.alignmentReport.strengths.push('✅ Documentation implemented (README, deployment guide)');
    } else if (this.projectAnalysis.hasReadme) {
      this.alignmentReport.score += 3;
      this.alignmentReport.improvements.push('⚠️  Consider adding deployment guide and additional documentation');
    } else {
      this.alignmentReport.improvements.push('❌ Missing documentation (README, deployment guide)');
    }
  }

  checkLabEnvironment() {
    this.alignmentReport.maxScore += 5;
    
    if (this.projectAnalysis.hasDockerConfig && this.projectAnalysis.hasCMLConfig) {
      this.alignmentReport.score += 5;
      this.alignmentReport.strengths.push('✅ Lab environment implemented (Docker, CML)');
    } else if (this.projectAnalysis.hasDockerConfig || this.projectAnalysis.hasCMLConfig) {
      this.alignmentReport.score += 3;
      this.alignmentReport.improvements.push('⚠️  Consider adding both Docker and CML lab configurations');
    } else {
      this.alignmentReport.improvements.push('❌ Missing lab environment configuration');
    }
  }

  generateDetailedRecommendations() {
    console.log('💡 Generating detailed recommendations based on Cisco documentation...');
    
    // Extract recommendations from Cisco documentation
    const catalystCenterData = this.ciscoData.get('catalyst_center_introduction');
    const catalystCenterSteps = this.ciscoData.get('catalyst_center_first_steps');
    
    if (catalystCenterData) {
      this.alignmentReport.recommendations.push({
        category: 'Data Models',
        priority: 'High',
        recommendation: 'Implement YAML data models as shown in Cisco documentation',
        details: 'Use the structure shown in Cisco docs: devices.nac.yaml, sites.nac.yaml, network_profiles.nac.yaml, etc.',
        ciscoReference: 'Catalyst Center Introduction'
      });
    }
    
    if (catalystCenterSteps) {
      this.alignmentReport.recommendations.push({
        category: 'Deployment Process',
        priority: 'High',
        recommendation: 'Follow step-by-step deployment process',
        details: 'Implement the 9-step process: Sites Validation → IP Pools Validation → Deployment → Additional Resources → etc.',
        ciscoReference: 'Catalyst Center First Steps'
      });
    }
    
    // Add specific technical recommendations
    this.alignmentReport.recommendations.push({
      category: 'Terraform Modules',
      priority: 'Medium',
      recommendation: 'Use Cisco-recommended Terraform module structure',
      details: 'Implement modules with proper source references: netascode/nac-catalystcenter/catalystcenter',
      ciscoReference: 'Terraform Modules documentation'
    });
    
    this.alignmentReport.recommendations.push({
      category: 'Configuration Management',
      priority: 'High',
      recommendation: 'Implement configuration drift detection',
      details: 'Use Terraform state management to detect and reconcile configuration drift',
      ciscoReference: 'Catalyst Center Provider documentation'
    });
    
    console.log('✅ Detailed recommendations generated\n');
  }

  generateAlignmentReport() {
    // Calculate final score
    this.alignmentReport.score = Math.round((this.alignmentReport.score / this.alignmentReport.maxScore) * 100);
    
    console.log('\n' + '='.repeat(80));
    console.log('🎯 CATALYST CENTER NETWORK AS CODE ALIGNMENT REPORT');
    console.log('='.repeat(80));
    
    console.log(`\n📊 Overall Alignment Score: ${this.alignmentReport.score}%`);
    
    if (this.alignmentReport.score >= 90) {
      console.log('🌟 Excellent! Your project is highly aligned with Cisco best practices.');
    } else if (this.alignmentReport.score >= 70) {
      console.log('✅ Good! Your project is well aligned with some areas for improvement.');
    } else if (this.alignmentReport.score >= 50) {
      console.log('⚠️  Fair. Your project has basic alignment but needs significant improvements.');
    } else {
      console.log('❌ Poor. Your project needs major improvements to align with Cisco best practices.');
    }

    console.log('\n💪 STRENGTHS:');
    this.alignmentReport.strengths.forEach(strength => console.log(`  ${strength}`));

    console.log('\n🔧 IMPROVEMENTS NEEDED:');
    this.alignmentReport.improvements.forEach(improvement => console.log(`  ${improvement}`));

    console.log('\n📋 DETAILED RECOMMENDATIONS:');
    this.alignmentReport.recommendations.forEach((rec, index) => {
      console.log(`\n${index + 1}. [${rec.priority}] ${rec.category}: ${rec.recommendation}`);
      console.log(`   Details: ${rec.details}`);
      console.log(`   Cisco Reference: ${rec.ciscoReference}`);
    });

    console.log('\n📈 PROJECT METRICS:');
    console.log(`  • Terraform Modules: ${this.projectAnalysis.terraformModuleCount}`);
    console.log(`  • Configuration Templates: ${this.projectAnalysis.templateCount}`);
    console.log(`  • Validation Scripts: ${this.projectAnalysis.scriptCount}`);
    console.log(`  • Test Files: ${this.projectAnalysis.testCount}`);
    console.log(`  • YAML Data Files: ${this.projectAnalysis.yamlFileCount}`);

    console.log('\n🎯 NEXT STEPS:');
    const highPriorityRecs = this.alignmentReport.recommendations.filter(r => r.priority === 'High');
    if (highPriorityRecs.length > 0) {
      console.log('  1. Address high-priority recommendations first');
      highPriorityRecs.forEach((rec, index) => {
        console.log(`     ${index + 1}. ${rec.recommendation}`);
      });
    }
    console.log('  2. Implement missing components identified in improvements');
    console.log('  3. Test and validate all implementations');
    console.log('  4. Document your data models and patterns');

    console.log('\n' + '='.repeat(80));
  }

  saveAnalysisResults() {
    const results = {
      timestamp: new Date().toISOString(),
      alignmentReport: this.alignmentReport,
      projectAnalysis: this.projectAnalysis,
      ciscoDataLoaded: this.ciscoData.size
    };

    const outputPath = path.join(this.projectRoot, 'catalyst_center_alignment_analysis.json');
    fs.writeFileSync(outputPath, JSON.stringify(results, null, 2));
    
    console.log(`\n💾 Analysis results saved to: ${outputPath}`);
  }
}

// Run the analysis
if (require.main === module) {
  const analyzer = new CatalystCenterAlignmentAnalyzer();
  analyzer.analyze().catch(console.error);
}

module.exports = CatalystCenterAlignmentAnalyzer;
