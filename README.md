# 🔍 GitHub Profile Analyzer

A powerful web-based tool for analyzing GitHub profiles with AI-powered insights, detailed statistics, and professional recommendations.

## ✨ Features

### 📊 **Comprehensive Analysis**
- **Profile Overview**: Complete user information and statistics
- **Repository Analysis**: Stars, forks, languages, and project diversity
- **Activity Assessment**: Commit patterns and contribution history
- **AI-Powered Insights**: Professional analysis using Gemini AI
- **Performance Scores**: Detailed ratings across multiple categories

### 🚀 **Fast & Responsive**
- **Instant Profile Loading**: Profile data shows immediately
- **Background AI Processing**: AI analysis loads separately
- **Real-time Updates**: Live progress indicators
- **Professional UI**: Clean, modern interface with dark theme

### 🎯 **Smart Analysis**
- **Technical Assessment**: Programming language expertise
- **Code Quality Metrics**: Based on stars, forks, and patterns
- **Community Engagement**: Follower/following analysis
- **Recommendations**: Actionable improvement suggestions
- **Score Breakdown**: 1-10 ratings with explanations

## 🛠️ Installation

### Prerequisites
- Python 3.7+
- GitHub API token
- Gemini API key

### Setup
1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/github-profile-analyzer.git
   cd github-profile-analyzer
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements_web.txt
   ```

3. **Configure API keys**
   Create a `config.json` file:
   ```json
   {
       "github_token": "your_github_token_here",
       "gemini_api_key": "your_gemini_api_key_here"
   }
   ```

4. **Run the application**
   ```bash
   python3 analyzer_api.py
   ```

5. **Open in browser**
   Navigate to `http://localhost:8080`

## 📖 Usage

### Web Interface
1. Open `http://localhost:8080` in your browser
2. Enter any GitHub username or profile URL
3. Click "Analyze Profile"
4. View instant profile data and AI analysis

### Command Line
```bash
python3 run_profile_analyzer.py
```

## 🔧 Configuration

### GitHub API Token
1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate a new token with `public_repo` and `read:user` permissions
3. Add to `config.json`

### Gemini API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add to `config.json`

## 📁 Project Structure

```
github-profile-analyzer/
├── analyzer_api.py              # Flask backend API
├── github_profile_analyzer.py   # Core analysis logic
├── github_analyzer_web.html     # Web interface
├── analyzer_styles.css          # Styling
├── analyzer_script.js           # Frontend logic
├── run_profile_analyzer.py      # CLI runner
├── run_web_analyzer.py          # Web runner
├── requirements_web.txt         # Dependencies
└── README.md                    # This file
```

## 🎨 Features in Detail

### Profile Analysis
- **Basic Info**: Name, bio, location, company
- **Statistics**: Followers, following, public repos
- **Account Age**: Creation date and activity timeline

### Repository Insights
- **Total Stats**: Stars, forks, watchers
- **Language Distribution**: Most used programming languages
- **Project Topics**: Categorized by technology and purpose
- **Quality Metrics**: Average stars per repository

### AI-Powered Analysis
- **Profile Overview**: Professional assessment
- **Technical Analysis**: Programming expertise evaluation
- **Activity Assessment**: Contribution patterns and consistency
- **Repository Quality**: Organization and documentation
- **Recommendations**: Specific improvement suggestions
- **Performance Scores**: Detailed 1-10 ratings

## 🚀 Performance

- **Profile Data**: Loads in 1-2 seconds
- **AI Analysis**: Processes in background (30-60 seconds)
- **Timeout Protection**: 120s API timeout, 150s frontend timeout
- **Error Handling**: Graceful fallbacks and user feedback

## 🔒 Security

- **API Key Protection**: Keys stored in local config file
- **Rate Limiting**: Built-in GitHub API rate limit handling
- **Error Handling**: Secure error messages without sensitive data

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **GitHub API** for profile and repository data
- **Google Gemini AI** for intelligent analysis
- **Flask** for the web framework
- **Font Awesome** for icons

## 📞 Support

If you encounter any issues or have questions:
1. Check the GitHub Issues page
2. Create a new issue with detailed description
3. Include error logs and steps to reproduce

---

**Made with ❤️ for the GitHub community**
