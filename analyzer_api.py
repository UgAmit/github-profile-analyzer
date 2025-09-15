#!/usr/bin/env python3
"""
GitHub Profile Analyzer API
Flask backend to serve the web interface
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import os
from github_profile_analyzer import GitHubProfileAnalyzer

app = Flask(__name__)
CORS(app)

# Initialize the analyzer
analyzer = None

def init_analyzer():
    global analyzer
    try:
        analyzer = GitHubProfileAnalyzer()
        return True
    except Exception as e:
        print(f"Error initializing analyzer: {e}")
        return False

@app.route('/')
def serve_index():
    return send_from_directory('.', 'github_analyzer_web.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

@app.route('/api/analyze', methods=['POST'])
def analyze_profile():
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        
        if not username:
            return jsonify({'error': 'Username is required'}), 400
        
        if not analyzer:
            return jsonify({'error': 'Analyzer not initialized'}), 500
        
        # Extract username from URL if needed
        username = analyzer.extract_username_from_url(username)
        
        # Get user profile
        user = analyzer.get_user_profile(username)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get repositories
        repos = analyzer.get_repositories(user)
        
        # Get contribution stats
        contribution_stats = analyzer.get_contribution_stats(user)
        
        # Analyze repositories
        repo_stats = analyzer.analyze_repositories(repos)
        
        # Get commit activity
        commit_stats = analyzer.get_commit_activity(repos)
        
        # Prepare response data first (without AI analysis)
        response_data = {
            'profile': {
                'name': user.name or 'Not provided',
                'username': user.login,
                'bio': user.bio or 'Not provided',
                'location': user.location or 'Not provided',
                'company': user.company or 'Not provided',
                'blog': user.blog or 'Not provided',
                'avatar_url': user.avatar_url,
                'followers': user.followers,
                'following': user.following,
                'public_repos': user.public_repos,
                'created_at': user.created_at.strftime('%Y-%m-%d') if user.created_at else 'Unknown'
            },
            'repositories': repo_stats,
            'activity': {
                'recent_commits_30_days': commit_stats.get('recent_commits_30_days', 0),
                'total_events': contribution_stats.get('total_events', 0),
                'activity_level': get_activity_level(commit_stats.get('recent_commits_30_days', 0))
            },
            'ai_analysis': 'Generating AI analysis...',  # Placeholder
            'scores': generate_scores(repo_stats, contribution_stats, commit_stats)
        }
        
        # Return profile data immediately
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ai-analysis', methods=['POST'])
def generate_ai_analysis():
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        
        if not username:
            return jsonify({'error': 'Username is required'}), 400
        
        if not analyzer:
            return jsonify({'error': 'Analyzer not initialized'}), 500
        
        # Extract username from URL if needed
        username = analyzer.extract_username_from_url(username)
        
        # Get user profile
        user = analyzer.get_user_profile(username)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get repositories
        repos = analyzer.get_repositories(user)
        
        # Get contribution stats
        contribution_stats = analyzer.get_contribution_stats(user)
        
        # Analyze repositories
        repo_stats = analyzer.analyze_repositories(repos)
        
        # Get commit activity
        commit_stats = analyzer.get_commit_activity(repos)
        
        # Generate AI analysis
        ai_analysis = analyzer.generate_ai_analysis(username, user, repo_stats, contribution_stats, commit_stats)
        
        return jsonify({'ai_analysis': ai_analysis})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def get_activity_level(commits):
    if commits >= 50:
        return {'level': 'high', 'label': 'Very Active', 'color': '#10b981'}
    elif commits >= 20:
        return {'level': 'medium', 'label': 'Active', 'color': '#f59e0b'}
    else:
        return {'level': 'low', 'label': 'Low Activity', 'color': '#ef4444'}

def generate_scores(repo_stats, contribution_stats, commit_stats):
    """Generate scores based on the analysis data"""
    # Calculate scores based on various metrics
    total_stars = repo_stats.get('total_stars', 0)
    total_repos = repo_stats.get('total_repos', 0)
    recent_commits = commit_stats.get('recent_commits_30_days', 0)
    total_events = contribution_stats.get('total_events', 0)
    
    # Code Quality (based on stars per repo and repository count)
    avg_stars = total_stars / total_repos if total_repos > 0 else 0
    code_quality = min(10, max(1, int(avg_stars / 5) + 3))
    
    # Activity Level (based on recent commits)
    activity_level = min(10, max(1, int(recent_commits / 5) + 3))
    
    # Documentation (based on repository count and activity)
    documentation = min(10, max(1, int(total_repos / 10) + 4))
    
    # Community Engagement (based on followers and events)
    community_engagement = min(10, max(1, int(total_events / 100) + 3))
    
    # Project Diversity (based on language diversity)
    languages = repo_stats.get('languages', {})
    project_diversity = min(10, max(1, len(languages) + 2))
    
    # Overall Profile (average of all scores)
    overall_profile = int((code_quality + activity_level + documentation + 
                          community_engagement + project_diversity) / 5)
    
    return {
        'code_quality': code_quality,
        'activity_level': activity_level,
        'documentation': documentation,
        'community_engagement': community_engagement,
        'project_diversity': project_diversity,
        'overall_profile': overall_profile
    }

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'analyzer_initialized': analyzer is not None})

if __name__ == '__main__':
    print("🚀 Starting GitHub Profile Analyzer API...")
    
    if not init_analyzer():
        print("❌ Failed to initialize analyzer. Please check your configuration.")
        exit(1)
    
    print("✅ Analyzer initialized successfully")
    print("🌐 Starting web server on http://localhost:8080")
    
    app.run(host='0.0.0.0', port=8080, debug=True)
