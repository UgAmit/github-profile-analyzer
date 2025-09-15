#!/usr/bin/env python3
"""
GitHub Profile Analyzer - Complete Profile Analysis Tool
This tool analyzes any GitHub profile and generates comprehensive stats and reviews using Gemini AI.
"""

import os
import sys
import json
import requests
from datetime import datetime, timedelta
from github import Github
import time
import re
from collections import Counter, defaultdict

class GitHubProfileAnalyzer:
    def __init__(self, config_file="config.json"):
        self.config = self.load_config(config_file)
        self.github = Github(self.config['github_token'])
        self.gemini_api_key = self.config.get('gemini_api_key')
        
    def load_config(self, config_file):
        """Load configuration from JSON file"""
        if not os.path.exists(config_file):
            print("❌ Config file not found. Please run the main bot first to create config.json")
            sys.exit(1)
        
        with open(config_file, 'r') as f:
            return json.load(f)
    
    def ask_gemini(self, prompt, max_tokens=2000):
        """Ask Gemini AI to generate content"""
        if not self.gemini_api_key:
            return "AI analysis not available - Gemini API key missing"
        
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        headers = {
            'Content-Type': 'application/json',
            'X-goog-api-key': self.gemini_api_key
        }
        
        data = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        }
                    ]
                }
            ],
            "generationConfig": {
                "maxOutputTokens": max_tokens,
                "temperature": 0.7
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=120)
            response.raise_for_status()
            result = response.json()
            
            if 'candidates' in result and len(result['candidates']) > 0:
                return result['candidates'][0]['content']['parts'][0]['text']
            else:
                return "AI analysis failed"
        except requests.exceptions.Timeout:
            print("⚠️  Gemini API timeout - analysis taking too long")
            return "AI analysis timed out - please try again"
        except Exception as e:
            print(f"⚠️  Gemini API error: {e}")
            return "AI analysis failed"
    
    def extract_username_from_url(self, url):
        """Extract username from GitHub profile URL"""
        # Handle different URL formats
        patterns = [
            r'github\.com/([^/]+)/?$',  # github.com/username
            r'github\.com/([^/]+)/?$',  # github.com/username/
            r'@([^/]+)',                # @username
            r'^([^/]+)$'                # just username
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return url.strip()
    
    def get_user_profile(self, username):
        """Get GitHub user profile"""
        try:
            user = self.github.get_user(username)
            return user
        except Exception as e:
            print(f"❌ Error fetching user profile: {e}")
            return None
    
    def get_repositories(self, user):
        """Get all repositories for the user"""
        try:
            repos = list(user.get_repos())
            return repos
        except Exception as e:
            print(f"❌ Error fetching repositories: {e}")
            return []
    
    def get_contribution_stats(self, user):
        """Get contribution statistics"""
        try:
            # Get events for the last year
            events = list(user.get_events())
            
            # Count different types of events
            event_types = Counter()
            languages = Counter()
            repos_contributed = set()
            commit_dates = []
            
            for event in events:
                event_types[event.type] += 1
                repos_contributed.add(event.repo.name if event.repo else 'Unknown')
                
                if event.type == 'PushEvent':
                    commit_dates.append(event.created_at)
                    # Try to get language info from repo
                    try:
                        if event.repo:
                            repo = self.github.get_repo(event.repo.id)
                            if repo.language:
                                languages[repo.language] += 1
                    except:
                        pass
            
            return {
                'total_events': len(events),
                'event_types': dict(event_types),
                'languages': dict(languages),
                'repos_contributed': len(repos_contributed),
                'commit_dates': commit_dates
            }
        except Exception as e:
            print(f"⚠️  Error getting contribution stats: {e}")
            return {}
    
    def analyze_repositories(self, repos):
        """Analyze repository statistics"""
        if not repos:
            return {}
        
        total_stars = sum(repo.stargazers_count for repo in repos)
        total_forks = sum(repo.forks_count for repo in repos)
        total_watchers = sum(repo.watchers_count for repo in repos)
        
        languages = Counter()
        topics = Counter()
        sizes = []
        created_dates = []
        updated_dates = []
        
        for repo in repos:
            # Language analysis
            if repo.language:
                languages[repo.language] += 1
            
            # Topics analysis
            for topic in repo.get_topics():
                topics[topic] += 1
            
            # Size analysis
            sizes.append(repo.size)
            created_dates.append(repo.created_at)
            updated_dates.append(repo.updated_at)
        
        # Calculate averages
        avg_size = sum(sizes) / len(sizes) if sizes else 0
        most_recent_update = max(updated_dates) if updated_dates else None
        oldest_repo = min(created_dates) if created_dates else None
        
        return {
            'total_repos': len(repos),
            'total_stars': total_stars,
            'total_forks': total_forks,
            'total_watchers': total_watchers,
            'avg_stars_per_repo': total_stars / len(repos) if repos else 0,
            'languages': dict(languages.most_common(10)),
            'topics': dict(topics.most_common(10)),
            'avg_size': avg_size,
            'most_recent_update': most_recent_update,
            'oldest_repo': oldest_repo,
            'public_repos': len([r for r in repos if not r.private]),
            'private_repos': len([r for r in repos if r.private])
        }
    
    def get_commit_activity(self, repos):
        """Analyze commit activity patterns"""
        if not repos:
            return {}
        
        commit_counts = []
        recent_commits = 0
        total_commits = 0
        
        # Get commits from last 30 days
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        for repo in repos[:10]:  # Limit to first 10 repos to avoid rate limits
            try:
                commits = list(repo.get_commits(since=thirty_days_ago))
                recent_commits += len(commits)
                
                # Get total commits (approximate)
                all_commits = list(repo.get_commits())
                total_commits += len(all_commits)
                
            except Exception as e:
                print(f"⚠️  Error getting commits for {repo.name}: {e}")
                continue
        
        return {
            'recent_commits_30_days': recent_commits,
            'total_commits_analyzed': total_commits,
            'avg_commits_per_repo': total_commits / len(repos) if repos else 0
        }
    
    def generate_ai_analysis(self, username, user, repo_stats, contribution_stats, commit_stats):
        """Generate AI-powered analysis using Gemini"""
        
        # Prepare data for AI analysis
        analysis_data = {
            'username': username,
            'name': user.name or 'Not provided',
            'bio': user.bio or 'Not provided',
            'location': user.location or 'Not provided',
            'company': user.company or 'Not provided',
            'blog': user.blog or 'Not provided',
            'followers': user.followers,
            'following': user.following,
            'public_repos': user.public_repos,
            'created_at': user.created_at.strftime('%Y-%m-%d') if user.created_at else 'Unknown',
            'repo_stats': repo_stats,
            'contribution_stats': contribution_stats,
            'commit_stats': commit_stats
        }
        
        prompt = f"""
        Analyze this GitHub profile and provide a structured analysis in the following EXACT format:

        **PROFILE OVERVIEW**
        Overall Assessment: [Brief 2-3 sentence assessment of the developer's profile]
        Professional Level: [Beginner/Intermediate/Advanced/Expert]
        Key Strengths: [List 3-4 main strengths]
        Areas for Improvement: [List 3-4 areas to improve]

        **TECHNICAL ANALYSIS**
        Primary Languages: [List top 3 programming languages with expertise level]
        Project Diversity: [Assessment of project variety and complexity]
        Code Quality Indicators: [Based on stars, forks, and repository patterns]
        Technical Expertise Score: [1-10 rating with brief explanation]

        **ACTIVITY ASSESSMENT**
        Activity Level: [Very Low/Low/Moderate/High/Very High]
        Consistency: [Assessment of regular contributions]
        Community Engagement: [Based on followers, following, and interactions]
        Recent Activity: [Assessment of last 30 days activity]

        **REPOSITORY QUALITY**
        Organization: [How well organized are the repositories]
        Documentation: [Quality of README files and documentation]
        Popularity: [Based on stars, forks, and watchers]
        Project Types: [Variety of project types and purposes]

        **RECOMMENDATIONS**
        Immediate Actions: [3 specific things to improve right now]
        Skill Development: [Technologies and skills to learn]
        Best Practices: [GitHub and coding best practices to adopt]
        Career Growth: [Suggestions for professional development]

        **SCORES** (Rate each 1-10):
        Code Quality: [score]/10 - [brief explanation]
        Activity Level: [score]/10 - [brief explanation]
        Documentation: [score]/10 - [brief explanation]
        Community Engagement: [score]/10 - [brief explanation]
        Project Diversity: [score]/10 - [brief explanation]
        Overall Profile: [score]/10 - [brief explanation]

        PROFILE DATA:
        Username: {analysis_data['username']}
        Name: {analysis_data['name']}
        Bio: {analysis_data['bio']}
        Location: {analysis_data['location']}
        Company: {analysis_data['company']}
        Followers: {analysis_data['followers']}
        Following: {analysis_data['following']}
        Public Repos: {analysis_data['public_repos']}
        Account Created: {analysis_data['created_at']}

        REPOSITORY STATS:
        Total Stars: {repo_stats.get('total_stars', 0)}
        Total Forks: {repo_stats.get('total_forks', 0)}
        Avg Stars per Repo: {repo_stats.get('avg_stars_per_repo', 0):.2f}
        Top Languages: {list(repo_stats.get('languages', {}).keys())[:5]}
        Top Topics: {list(repo_stats.get('topics', {}).keys())[:5]}

        ACTIVITY STATS:
        Recent Commits (30 days): {commit_stats.get('recent_commits_30_days', 0)}
        Total Events: {contribution_stats.get('total_events', 0)}
        """
        
        return self.ask_gemini(prompt, max_tokens=3000)
    
    def generate_visual_stats(self, username, user, repo_stats, contribution_stats, commit_stats):
        """Generate visual statistics display"""
        print("\n" + "="*80)
        print(f"📊 GITHUB PROFILE ANALYSIS: {username.upper()}")
        print("="*80)
        
        # Basic Profile Info
        print(f"\n👤 PROFILE INFORMATION")
        print("-" * 40)
        print(f"Name: {user.name or 'Not provided'}")
        print(f"Bio: {user.bio or 'Not provided'}")
        print(f"Location: {user.location or 'Not provided'}")
        print(f"Company: {user.company or 'Not provided'}")
        print(f"Blog: {user.blog or 'Not provided'}")
        print(f"Account Created: {user.created_at.strftime('%Y-%m-%d') if user.created_at else 'Unknown'}")
        
        # Social Stats
        print(f"\n📈 SOCIAL STATISTICS")
        print("-" * 40)
        print(f"Followers: {user.followers:,}")
        print(f"Following: {user.following:,}")
        print(f"Public Repositories: {user.public_repos:,}")
        
        # Repository Stats
        print(f"\n📚 REPOSITORY STATISTICS")
        print("-" * 40)
        print(f"Total Repositories: {repo_stats.get('total_repos', 0):,}")
        print(f"Total Stars: {repo_stats.get('total_stars', 0):,}")
        print(f"Total Forks: {repo_stats.get('total_forks', 0):,}")
        print(f"Total Watchers: {repo_stats.get('total_watchers', 0):,}")
        print(f"Average Stars per Repo: {repo_stats.get('avg_stars_per_repo', 0):.2f}")
        print(f"Public Repos: {repo_stats.get('public_repos', 0):,}")
        print(f"Private Repos: {repo_stats.get('private_repos', 0):,}")
        
        # Language Distribution
        if repo_stats.get('languages'):
            print(f"\n💻 TOP PROGRAMMING LANGUAGES")
            print("-" * 40)
            for lang, count in list(repo_stats['languages'].items())[:5]:
                percentage = (count / repo_stats['total_repos']) * 100
                bar = "█" * int(percentage / 2)
                print(f"{lang:15} {count:3d} repos ({percentage:5.1f}%) {bar}")
        
        # Topics
        if repo_stats.get('topics'):
            print(f"\n🏷️  TOP TOPICS")
            print("-" * 40)
            for topic, count in list(repo_stats['topics'].items())[:5]:
                print(f"#{topic:20} {count:3d} times")
        
        # Contribution Stats
        print(f"\n🎯 CONTRIBUTION STATISTICS")
        print("-" * 40)
        print(f"Total Events: {contribution_stats.get('total_events', 0):,}")
        print(f"Repositories Contributed To: {contribution_stats.get('repos_contributed', 0):,}")
        
        if contribution_stats.get('event_types'):
            print(f"\nEvent Types:")
            for event_type, count in contribution_stats['event_types'].items():
                print(f"  {event_type:20} {count:4d}")
        
        # Commit Activity
        print(f"\n📝 COMMIT ACTIVITY (Last 30 Days)")
        print("-" * 40)
        print(f"Recent Commits: {commit_stats.get('recent_commits_30_days', 0):,}")
        print(f"Total Commits Analyzed: {commit_stats.get('total_commits_analyzed', 0):,}")
        print(f"Average Commits per Repo: {commit_stats.get('avg_commits_per_repo', 0):.2f}")
        
        # Activity Level Assessment
        recent_commits = commit_stats.get('recent_commits_30_days', 0)
        if recent_commits >= 50:
            activity_level = "🔥 Very Active"
        elif recent_commits >= 20:
            activity_level = "⚡ Active"
        elif recent_commits >= 5:
            activity_level = "📈 Moderate"
        else:
            activity_level = "😴 Low Activity"
        
        print(f"\nActivity Level: {activity_level}")
        
        return True
    
    def analyze_profile(self, profile_url):
        """Main function to analyze a GitHub profile - Shows Complete Analysis (Stats + AI Review)"""
        print("🔍 Starting Complete GitHub Profile Analysis...")
        print("📊 This will show: Visual Stats + AI-Powered Review + Recommendations")
        print("="*80)
        
        # Extract username
        username = self.extract_username_from_url(profile_url)
        print(f"📝 Analyzing profile: {username}")
        
        # Get user profile
        print("📥 Fetching user profile...")
        user = self.get_user_profile(username)
        if not user:
            print("❌ Could not fetch user profile. Please check the username/URL.")
            return False
        
        # Get repositories
        print("📚 Fetching repositories...")
        repos = self.get_repositories(user)
        print(f"✅ Found {len(repos)} repositories")
        
        # Get contribution stats
        print("📊 Analyzing contribution statistics...")
        contribution_stats = self.get_contribution_stats(user)
        
        # Analyze repositories
        print("🔍 Analyzing repository statistics...")
        repo_stats = self.analyze_repositories(repos)
        
        # Get commit activity
        print("📝 Analyzing commit activity...")
        commit_stats = self.get_commit_activity(repos)
        
        # Generate visual stats
        print("📊 Generating statistics...")
        self.generate_visual_stats(username, user, repo_stats, contribution_stats, commit_stats)
        
        # Generate AI analysis
        print("\n🤖 Generating AI-powered analysis...")
        print("="*80)
        ai_analysis = self.generate_ai_analysis(username, user, repo_stats, contribution_stats, commit_stats)
        print(ai_analysis)
        
        # Save analysis to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"profile_analysis_{username}_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"GitHub Profile Analysis Report\n")
            f.write(f"Profile: {username}\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*80 + "\n\n")
            f.write(ai_analysis)
        
        print(f"\n💾 Analysis saved to: {filename}")
        print("\n🎉 Profile analysis completed!")
        
        return True
    
    def show_menu(self):
        """Show main menu"""
        print("\n" + "="*60)
        print("🔍 GitHub Profile Analyzer")
        print("="*60)
        print("1. 📊 Complete Analysis (Stats + AI Review)")
        print("2. ❌ Exit")
        print("="*60)
    
    def quick_stats_check(self, profile_url):
        """Quick stats check without AI analysis"""
        username = self.extract_username_from_url(profile_url)
        user = self.get_user_profile(username)
        if not user:
            return False
        
        repos = self.get_repositories(user)
        repo_stats = self.analyze_repositories(repos)
        
        print(f"\n📊 QUICK STATS: {username}")
        print("-" * 40)
        print(f"Followers: {user.followers:,}")
        print(f"Following: {user.following:,}")
        print(f"Public Repos: {user.public_repos:,}")
        print(f"Total Stars: {repo_stats.get('total_stars', 0):,}")
        print(f"Total Forks: {repo_stats.get('total_forks', 0):,}")
        print(f"Top Language: {list(repo_stats.get('languages', {}).keys())[0] if repo_stats.get('languages') else 'None'}")
        
        return True
    
    def run(self):
        """Main run loop"""
        while True:
            self.show_menu()
            
            try:
                choice = input("📝 Select option (1-2): ").strip()
                
                if choice == "1":
                    profile_url = input("🔗 Enter GitHub profile URL or username: ").strip()
                    if profile_url:
                        # Run complete analysis (includes all: stats + AI review)
                        self.analyze_profile(profile_url)
                    else:
                        print("❌ Please enter a valid profile URL or username")
                
                elif choice == "2":
                    print("👋 Goodbye!")
                    break
                
                else:
                    print("❌ Invalid choice. Please select 1-2.")
                
                input("\n⏸️  Press Enter to continue...")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                input("\n⏸️  Press Enter to continue...")

def main():
    """Main function"""
    print("🔍 GitHub Profile Analyzer")
    print("Complete Profile Analysis with AI")
    print()
    
    try:
        analyzer = GitHubProfileAnalyzer()
        analyzer.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Please check your configuration and try again.")

if __name__ == "__main__":
    main()
