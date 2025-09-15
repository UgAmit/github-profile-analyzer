// GitHub Profile Analyzer JavaScript
class GitHubAnalyzer {
    constructor() {
        this.apiBase = 'http://localhost:8080'; // Backend API endpoint
        this.currentProfile = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.setupLoadingSteps();
    }

    bindEvents() {
        const analyzeBtn = document.getElementById('analyzeBtn');
        const profileInput = document.getElementById('profileInput');
        const retryBtn = document.getElementById('retryBtn');
        const analyzeAnotherBtn = document.getElementById('analyzeAnother');
        const downloadReportBtn = document.getElementById('downloadReport');
        const shareProfileBtn = document.getElementById('shareProfile');

        analyzeBtn.addEventListener('click', () => this.analyzeProfile());
        profileInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.analyzeProfile();
        });
        retryBtn.addEventListener('click', () => this.analyzeProfile());
        analyzeAnotherBtn.addEventListener('click', () => this.resetAnalysis());
        downloadReportBtn.addEventListener('click', () => this.downloadReport());
        shareProfileBtn.addEventListener('click', () => this.shareProfile());
    }

    setupLoadingSteps() {
        const steps = document.querySelectorAll('.step');
        let currentStep = 0;

        const stepInterval = setInterval(() => {
            if (currentStep < steps.length) {
                steps[currentStep].classList.add('active');
                currentStep++;
            } else {
                clearInterval(stepInterval);
            }
        }, 1000);
    }

    async analyzeProfile() {
        const profileInput = document.getElementById('profileInput');
        const username = profileInput.value.trim();

        if (!username) {
            this.showError('Please enter a GitHub username or profile URL');
            return;
        }

        this.showLoading();
        this.hideError();
        this.hideResults();

        try {
            this.updateLoadingMessage('Fetching profile data...');
            const profileData = await this.fetchProfileData(username);
            this.updateLoadingMessage('Processing analysis...');
            this.displayResults(profileData);
        } catch (error) {
            console.error('Analysis error:', error);
            if (error.message.includes('timeout') || error.message.includes('timed out')) {
                this.showError('Analysis is taking longer than expected. Please try again with a different username or check your internet connection.');
            } else {
                this.showError(error.message);
            }
        }
    }

    async fetchProfileData(username) {
        try {
            // Create AbortController for timeout
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 150000); // 150 second timeout

            const response = await fetch(`${this.apiBase}/api/analyze`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ username: username }),
                signal: controller.signal
            });

            clearTimeout(timeoutId);

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Failed to analyze profile');
            }

            const data = await response.json();
            return data;
        } catch (error) {
            console.error('API Error:', error);
            if (error.name === 'AbortError') {
                throw new Error('Request timed out. Please try again.');
            }
            throw error;
        }
    }


    displayResults(data) {
        this.currentProfile = data;
        this.populateProfileInfo(data.profile);
        this.populateRepositoryStats(data.repositories);
        this.populateActivityStats(data.activity);
        this.populateLanguageChart(data.repositories.languages);
        this.populateTopics(data.repositories.topics);
        this.populateScores(data.scores);
        this.showResults();
        this.addAnimations();
        
        // Show AI processing state
        this.showAIProcessing();
        
        // Fetch AI analysis separately
        this.fetchAIAnalysis(data.profile.username);
    }

    async fetchAIAnalysis(username) {
        try {
            const response = await fetch(`${this.apiBase}/api/ai-analysis`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ username: username })
            });

            if (!response.ok) {
                throw new Error('Failed to fetch AI analysis');
            }

            const data = await response.json();
            this.populateAIAnalysis(data.ai_analysis);
            this.hideAIProcessing();
        } catch (error) {
            console.error('AI Analysis error:', error);
            this.hideAIProcessing();
            // Show error in AI section
            const aiAnalysisGrid = document.getElementById('aiAnalysisGrid');
            aiAnalysisGrid.innerHTML = `
                <div class="ai-section">
                    <div class="ai-section-title">
                        <div class="ai-section-icon">
                            <i class="fas fa-exclamation-triangle"></i>
                        </div>
                        AI Analysis Error
                    </div>
                    <div class="ai-section-content">
                        <p>AI analysis failed to load. Please try again later.</p>
                    </div>
                </div>
            `;
        }
    }

    showAIProcessing() {
        const aiAnalysisGrid = document.getElementById('aiAnalysisGrid');
        aiAnalysisGrid.innerHTML = `
            <div class="ai-processing-state">
                <div class="processing-icon">
                    <i class="fas fa-brain animate-pulse"></i>
                </div>
                <h3>Generating AI Insights...</h3>
                <p>Our AI is analyzing the profile data and generating personalized insights</p>
                <div class="processing-steps">
                    <div class="processing-step active">
                        <i class="fas fa-user"></i>
                        <span>Analyzing Profile</span>
                    </div>
                    <div class="processing-step">
                        <i class="fas fa-code"></i>
                        <span>Evaluating Code Quality</span>
                    </div>
                    <div class="processing-step">
                        <i class="fas fa-chart-line"></i>
                        <span>Assessing Activity</span>
                    </div>
                    <div class="processing-step">
                        <i class="fas fa-lightbulb"></i>
                        <span>Generating Recommendations</span>
                    </div>
                </div>
                <div class="processing-progress">
                    <div class="progress-bar">
                        <div class="progress-fill"></div>
                    </div>
                </div>
            </div>
        `;
        
        // Animate processing steps
        this.animateProcessingSteps();
    }

    animateProcessingSteps() {
        const steps = document.querySelectorAll('.processing-step');
        let currentStep = 0;
        
        const stepInterval = setInterval(() => {
            if (currentStep < steps.length) {
                steps[currentStep].classList.add('active');
                currentStep++;
            } else {
                clearInterval(stepInterval);
            }
        }, 600);
    }

    hideAIProcessing() {
        // The AI analysis will replace the processing state
    }

    addAnimations() {
        // Add staggered animations to cards
        const cards = document.querySelectorAll('.card');
        cards.forEach((card, index) => {
            card.classList.add('fade-in');
            card.style.animationDelay = `${index * 0.1}s`;
        });

        // Add animations to AI sections
        const aiSections = document.querySelectorAll('.ai-section');
        aiSections.forEach((section, index) => {
            section.classList.add('animate-fadeInUp');
            section.style.animationDelay = `${index * 0.2}s`;
        });

        // Add pulse animation to important elements
        const importantElements = document.querySelectorAll('.stat-number, .metric-value');
        importantElements.forEach(element => {
            element.classList.add('animate-pulse');
        });

        // Add floating animation to profile avatar
        const avatar = document.getElementById('profileAvatar');
        if (avatar) {
            avatar.classList.add('floating-element');
        }
    }

    populateProfileInfo(profile) {
        document.getElementById('profileAvatar').src = profile.avatar_url;
        document.getElementById('profileName').textContent = profile.name;
        document.getElementById('profileUsername').textContent = `@${profile.username}`;
        document.getElementById('profileBio').textContent = profile.bio;
        document.getElementById('profileLocation').textContent = profile.location;
        document.getElementById('profileCompany').textContent = profile.company;
        document.getElementById('profileBlog').textContent = profile.blog;
        document.getElementById('profileBlog').href = profile.blog;
        document.getElementById('followersCount').textContent = profile.followers.toLocaleString();
        document.getElementById('followingCount').textContent = profile.following.toLocaleString();
        document.getElementById('reposCount').textContent = profile.public_repos.toLocaleString();
    }

    populateRepositoryStats(repos) {
        document.getElementById('totalStars').textContent = repos.total_stars.toLocaleString();
        document.getElementById('totalForks').textContent = repos.total_forks.toLocaleString();
        document.getElementById('totalWatchers').textContent = repos.total_watchers.toLocaleString();
        document.getElementById('avgStars').textContent = repos.avg_stars_per_repo.toFixed(1);
        document.getElementById('publicRepos').textContent = repos.public_repos.toLocaleString();
        document.getElementById('privateRepos').textContent = repos.private_repos.toLocaleString();
    }

    populateActivityStats(activity) {
        document.getElementById('recentCommits').textContent = activity.recent_commits_30_days.toLocaleString();
        document.getElementById('totalEvents').textContent = activity.total_events.toLocaleString();
        
        const activityLevel = document.getElementById('activityLevel');
        const activityIcon = activityLevel.querySelector('.activity-icon i');
        const activityDesc = activityLevel.querySelector('.activity-desc');
        
        activityIcon.className = `fas fa-circle`;
        activityIcon.style.color = activity.activity_level.color;
        activityDesc.textContent = activity.activity_level.label;
    }

    populateLanguageChart(languages) {
        const container = document.getElementById('languageChart');
        container.innerHTML = '';

        const sortedLanguages = Object.entries(languages)
            .sort(([,a], [,b]) => b - a)
            .slice(0, 5);

        const maxCount = Math.max(...sortedLanguages.map(([,count]) => count));

        sortedLanguages.forEach(([lang, count]) => {
            const percentage = (count / maxCount) * 100;
            const item = document.createElement('div');
            item.className = 'language-item';
            item.innerHTML = `
                <div class="language-name">${lang}</div>
                <div class="language-bar">
                    <div class="language-fill" style="width: ${percentage}%"></div>
                </div>
                <div class="language-count">${count}</div>
            `;
            container.appendChild(item);
        });
    }

    populateTopics(topics) {
        const container = document.getElementById('topicsContainer');
        container.innerHTML = '';

        const sortedTopics = Object.entries(topics)
            .sort(([,a], [,b]) => b - a)
            .slice(0, 8);

        sortedTopics.forEach(([topic, count]) => {
            const tag = document.createElement('div');
            tag.className = 'topic-tag';
            tag.textContent = `#${topic}`;
            container.appendChild(tag);
        });
    }

    populateAIAnalysis(analysis) {
        // Create visual analysis format
        this.createVisualAIAnalysis(analysis);
        
        // Also populate the text version as fallback
        document.getElementById('aiAnalysisContent').innerHTML = analysis;
    }

    createVisualAIAnalysis(analysis) {
        const grid = document.getElementById('aiAnalysisGrid');
        grid.innerHTML = '';

        // Parse the analysis text to extract structured data
        const sections = this.parseAIAnalysis(analysis);
        
        // Create visual sections
        sections.forEach(section => {
            const sectionElement = this.createAISection(section);
            grid.appendChild(sectionElement);
        });
    }

    parseAIAnalysis(analysis) {
        // Parse the AI analysis text into structured sections
        const sections = [];
        
        // Extract Profile Overview
        const overviewMatch = analysis.match(/\*\*PROFILE OVERVIEW\*\*(.*?)(?=\*\*TECHNICAL ANALYSIS\*\*|$)/s);
        if (overviewMatch) {
            sections.push({
                type: 'overview',
                title: 'Profile Overview',
                icon: 'fas fa-user',
                content: overviewMatch[1].trim(),
                strengths: this.extractStrengths(overviewMatch[1]),
                weaknesses: this.extractWeaknesses(overviewMatch[1])
            });
        }

        // Extract Technical Analysis
        const technicalMatch = analysis.match(/\*\*TECHNICAL ANALYSIS\*\*(.*?)(?=\*\*ACTIVITY ASSESSMENT\*\*|$)/s);
        if (technicalMatch) {
            sections.push({
                type: 'technical',
                title: 'Technical Analysis',
                icon: 'fas fa-code',
                content: technicalMatch[1].trim(),
                metrics: this.extractTechnicalMetrics(technicalMatch[1])
            });
        }

        // Extract Activity Assessment
        const activityMatch = analysis.match(/\*\*ACTIVITY ASSESSMENT\*\*(.*?)(?=\*\*REPOSITORY QUALITY\*\*|$)/s);
        if (activityMatch) {
            sections.push({
                type: 'activity',
                title: 'Activity Assessment',
                icon: 'fas fa-chart-line',
                content: activityMatch[1].trim(),
                timeline: this.extractActivityTimeline(activityMatch[1])
            });
        }

        // Extract Repository Quality
        const repoMatch = analysis.match(/\*\*REPOSITORY QUALITY\*\*(.*?)(?=\*\*RECOMMENDATIONS\*\*|$)/s);
        if (repoMatch) {
            sections.push({
                type: 'repository',
                title: 'Repository Quality',
                icon: 'fas fa-folder',
                content: repoMatch[1].trim(),
                qualityMetrics: this.extractQualityMetrics(repoMatch[1])
            });
        }

        // Extract Recommendations
        const recommendationsMatch = analysis.match(/\*\*RECOMMENDATIONS\*\*(.*?)(?=\*\*SCORES\*\*|$)/s);
        if (recommendationsMatch) {
            sections.push({
                type: 'recommendations',
                title: 'Recommendations',
                icon: 'fas fa-lightbulb',
                content: recommendationsMatch[1].trim(),
                recommendations: this.extractRecommendations(recommendationsMatch[1])
            });
        }

        // Extract Scores
        const scoresMatch = analysis.match(/\*\*SCORES\*\*(.*?)$/s);
        if (scoresMatch) {
            sections.push({
                type: 'scores',
                title: 'Performance Scores',
                icon: 'fas fa-star',
                content: scoresMatch[1].trim(),
                scores: this.extractScores(scoresMatch[1])
            });
        }

        return sections;
    }

    extractStrengths(text) {
        const strengths = [];
        const strengthRegex = /Key Strengths:\s*(.*?)(?=Areas for Improvement:|$)/s;
        const match = text.match(strengthRegex);
        if (match) {
            const items = match[1].split(/[,\n]/).filter(item => item.trim());
            items.forEach(item => {
                const cleanItem = item.replace(/^\s*[-•]\s*/, '').trim();
                if (cleanItem && cleanItem.length > 5) strengths.push(cleanItem);
            });
        }
        return strengths.slice(0, 4); // Limit to 4 strengths
    }

    extractWeaknesses(text) {
        const weaknesses = [];
        const weaknessRegex = /Areas for Improvement:\s*(.*?)(?=Primary Languages:|$)/s;
        const match = text.match(weaknessRegex);
        if (match) {
            const items = match[1].split(/[,\n]/).filter(item => item.trim());
            items.forEach(item => {
                const cleanItem = item.replace(/^\s*[-•]\s*/, '').trim();
                if (cleanItem && cleanItem.length > 5) weaknesses.push(cleanItem);
            });
        }
        return weaknesses.slice(0, 4); // Limit to 4 weaknesses
    }

    extractTechnicalMetrics(text) {
        const metrics = [];
        const languages = text.match(/languages?[:\s]+([^.]+)/gi);
        if (languages) {
            metrics.push({ label: 'Languages', value: languages[0].split(':')[1]?.trim() || 'Multiple' });
        }
        return metrics;
    }

    extractActivityTimeline(text) {
        const timeline = [];
        const activityItems = text.split(/[.!?]+/).filter(item => item.trim().length > 20);
        activityItems.forEach((item, index) => {
            if (item.trim()) {
                timeline.push({
                    title: `Activity Point ${index + 1}`,
                    description: item.trim()
                });
            }
        });
        return timeline.slice(0, 3); // Limit to 3 items
    }

    extractQualityMetrics(text) {
        const metrics = [];
        if (text.includes('high') || text.includes('good')) {
            metrics.push({ label: 'Quality Level', value: 'High' });
        } else if (text.includes('medium') || text.includes('average')) {
            metrics.push({ label: 'Quality Level', value: 'Medium' });
        } else {
            metrics.push({ label: 'Quality Level', value: 'Needs Improvement' });
        }
        return metrics;
    }

    extractRecommendations(text) {
        const recommendations = [];
        const immediateActions = text.match(/Immediate Actions:\s*(.*?)(?=Skill Development:|$)/s);
        const skillDev = text.match(/Skill Development:\s*(.*?)(?=Best Practices:|$)/s);
        const bestPractices = text.match(/Best Practices:\s*(.*?)(?=Career Growth:|$)/s);
        
        [immediateActions, skillDev, bestPractices].forEach(section => {
            if (section) {
                const items = section[1].split(/[,\n]/).filter(item => item.trim());
                items.forEach(item => {
                    const cleanItem = item.replace(/^\s*[-•]\s*/, '').trim();
                    if (cleanItem && cleanItem.length > 10) {
                        recommendations.push(cleanItem);
                    }
                });
            }
        });
        return recommendations.slice(0, 6); // Limit to 6 recommendations
    }

    extractScores(text) {
        const scores = [];
        const scoreRegex = /(\w+(?:\s+\w+)*):\s*(\d+)\/10\s*-\s*([^-\n]+)/g;
        let match;
        
        while ((match = scoreRegex.exec(text)) !== null) {
            const category = match[1].trim();
            const score = parseInt(match[2]);
            const explanation = match[3].trim();
            
            scores.push({
                category: category,
                score: score,
                explanation: explanation
            });
        }
        
        return scores;
    }

    createAISection(section) {
        const sectionDiv = document.createElement('div');
        sectionDiv.className = 'ai-section';

        let content = `
            <div class="ai-section-title">
                <div class="ai-section-icon">
                    <i class="${section.icon}"></i>
                </div>
                ${section.title}
            </div>
            <div class="ai-section-content">
        `;

        // Add content based on section type
        if (section.type === 'overview') {
            content += this.createOverviewContent(section);
        } else if (section.type === 'technical') {
            content += this.createTechnicalContent(section);
        } else if (section.type === 'activity') {
            content += this.createActivityContent(section);
        } else if (section.type === 'repository') {
            content += this.createRepositoryContent(section);
        } else if (section.type === 'recommendations') {
            content += this.createRecommendationsContent(section);
        } else if (section.type === 'scores') {
            content += this.createScoresContent(section);
        }

        content += '</div>';
        sectionDiv.innerHTML = content;
        return sectionDiv;
    }

    createOverviewContent(section) {
        let content = '';
        
        if (section.strengths && section.strengths.length > 0) {
            content += '<div class="analysis-tags">';
            section.strengths.forEach(strength => {
                content += `<span class="analysis-tag positive">${strength}</span>`;
            });
            content += '</div>';
        }

        if (section.weaknesses && section.weaknesses.length > 0) {
            content += '<div class="analysis-tags">';
            section.weaknesses.forEach(weakness => {
                content += `<span class="analysis-tag negative">${weakness}</span>`;
            });
            content += '</div>';
        }

        return content;
    }

    createTechnicalContent(section) {
        let content = '<div class="analysis-metrics">';
        
        if (section.metrics) {
            section.metrics.forEach(metric => {
                content += `
                    <div class="metric-card">
                        <div class="metric-value">${metric.value}</div>
                        <div class="metric-label">${metric.label}</div>
                    </div>
                `;
            });
        }

        content += '</div>';
        return content;
    }

    createActivityContent(section) {
        let content = '<div class="analysis-timeline">';
        
        if (section.timeline) {
            section.timeline.forEach(item => {
                content += `
                    <div class="timeline-item">
                        <div class="timeline-content">
                            <div class="timeline-title">${item.title}</div>
                            <div class="timeline-desc">${item.description}</div>
                        </div>
                    </div>
                `;
            });
        }

        content += '</div>';
        return content;
    }

    createRepositoryContent(section) {
        let content = '<div class="analysis-metrics">';
        
        if (section.qualityMetrics) {
            section.qualityMetrics.forEach(metric => {
                const value = metric.value === 'High' ? 'Excellent' : 
                            metric.value === 'Medium' ? 'Good' : 'Needs Work';
                content += `
                    <div class="metric-card">
                        <div class="metric-value">${value}</div>
                        <div class="metric-label">${metric.label}</div>
                    </div>
                `;
            });
        }

        content += '</div>';
        return content;
    }

    createRecommendationsContent(section) {
        let content = '';
        
        if (section.recommendations && section.recommendations.length > 0) {
            section.recommendations.forEach(rec => {
                content += `
                    <div class="recommendation-item">
                        <i class="fas fa-arrow-right recommendation-icon"></i>
                        <div>${rec}</div>
                    </div>
                `;
            });
        }

        return content;
    }

    createScoresContent(section) {
        let content = '';
        
        if (section.scores && section.scores.length > 0) {
            content += '<div class="scores-grid">';
            section.scores.forEach(score => {
                const percentage = (score.score / 10) * 100;
                content += `
                    <div class="score-item">
                        <div class="score-label">${score.category}</div>
                        <div class="score-bar">
                            <div class="score-fill" style="width: ${percentage}%"></div>
                        </div>
                        <div class="score-value">${score.score}/10</div>
                        <div class="score-explanation">${score.explanation}</div>
                    </div>
                `;
            });
            content += '</div>';
        }

        return content;
    }

    populateScores(scores) {
        const scoreMappings = {
            'codeQuality': 'code_quality',
            'activity': 'activity_level', 
            'documentation': 'documentation',
            'community': 'community_engagement',
            'diversity': 'project_diversity',
            'overall': 'overall_profile'
        };

        Object.entries(scoreMappings).forEach(([field, scoreKey]) => {
            const scoreValue = scores[scoreKey];
            const scoreElement = document.getElementById(`${field}Score`);
            const valueElement = document.getElementById(`${field}Value`);
            
            if (scoreElement && valueElement && scoreValue !== undefined) {
                scoreElement.style.width = `${scoreValue * 10}%`;
                valueElement.textContent = `${scoreValue}/10`;
            }
        });
    }

    showLoading() {
        document.getElementById('loadingState').classList.remove('hidden');
        document.getElementById('resultsSection').classList.add('hidden');
        document.getElementById('errorState').classList.add('hidden');
    }

    updateLoadingMessage(message) {
        const loadingText = document.querySelector('#loadingState p');
        if (loadingText) {
            loadingText.textContent = message;
        }
    }

    showResults() {
        document.getElementById('loadingState').classList.add('hidden');
        document.getElementById('resultsSection').classList.remove('hidden');
        document.getElementById('errorState').classList.add('hidden');
    }

    showError(message) {
        document.getElementById('loadingState').classList.add('hidden');
        document.getElementById('resultsSection').classList.add('hidden');
        document.getElementById('errorState').classList.remove('hidden');
        document.getElementById('errorMessage').textContent = message;
    }

    hideError() {
        document.getElementById('errorState').classList.add('hidden');
    }

    hideResults() {
        document.getElementById('resultsSection').classList.add('hidden');
    }

    resetAnalysis() {
        document.getElementById('profileInput').value = '';
        document.getElementById('resultsSection').classList.add('hidden');
        document.getElementById('errorState').classList.add('hidden');
        document.getElementById('loadingState').classList.add('hidden');
        this.currentProfile = null;
    }

    downloadReport() {
        if (!this.currentProfile) return;

        const reportData = {
            profile: this.currentProfile.profile,
            repositories: this.currentProfile.repositories,
            activity: this.currentProfile.activity,
            ai_analysis: this.currentProfile.ai_analysis,
            scores: this.currentProfile.scores,
            generated_at: new Date().toISOString()
        };

        const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `github-analysis-${this.currentProfile.profile.username}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }

    shareProfile() {
        if (!this.currentProfile) return;

        const shareText = `Check out this GitHub profile analysis for @${this.currentProfile.profile.username}`;
        const shareUrl = window.location.href;

        if (navigator.share) {
            navigator.share({
                title: 'GitHub Profile Analysis',
                text: shareText,
                url: shareUrl
            });
        } else {
            // Fallback to copying to clipboard
            navigator.clipboard.writeText(`${shareText} - ${shareUrl}`);
            alert('Analysis link copied to clipboard!');
        }
    }
}

// Initialize the analyzer when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new GitHubAnalyzer();
});

// Add some interactive effects
document.addEventListener('DOMContentLoaded', () => {
    // Add hover effects to cards
    const cards = document.querySelectorAll('.card');
    cards.forEach(card => {
        card.addEventListener('mouseenter', () => {
            card.style.transform = 'translateY(-2px)';
            card.style.boxShadow = '0 8px 25px rgba(139, 92, 246, 0.15)';
        });
        
        card.addEventListener('mouseleave', () => {
            card.style.transform = 'translateY(0)';
            card.style.boxShadow = 'none';
        });
    });

    // Add typing effect to search input
    const searchInput = document.getElementById('profileInput');
    const placeholder = searchInput.placeholder;
    let i = 0;
    
    const typeEffect = () => {
        if (i < placeholder.length) {
            searchInput.placeholder = placeholder.substring(0, i + 1);
            i++;
            setTimeout(typeEffect, 100);
        } else {
            setTimeout(() => {
                i = 0;
                searchInput.placeholder = '';
                typeEffect();
            }, 2000);
        }
    };
    
    // Start typing effect after a delay
    setTimeout(typeEffect, 1000);
});
