# AI-Based Skill Gap Analyzer for Students

A comprehensive web application that helps students identify skill gaps for their target job roles and provides personalized learning roadmaps with course recommendations.

## 🎯 Features

- **Skill Analysis**: Compare your skills with industry requirements
- **Match Percentage**: Visual representation of how well you match the job requirements
- **Gap Identification**: Clearly shows which skills you're missing
- **Learning Roadmap**: Step-by-step guide to acquire missing skills
- **Course Recommendations**: Curated courses from top platforms (Coursera, Udemy, freeCodeCamp)
- **Career Tips**: Professional advice for each job role
- **Modern UI**: Clean, responsive design with animations

## 📋 Supported Job Roles

1. Data Analyst
2. Web Developer
3. ML Engineer
4. Data Scientist
5. DevOps Engineer
6. Cybersecurity Analyst
7. Mobile App Developer

## 🚀 How to Run the Project

### Prerequisites
- Python 3.7 or higher installed
- Visual Studio Code (recommended)

### Installation Steps

1. **Open Terminal in VS Code**
   - Press `Ctrl + `` (backtick) or go to Terminal → New Terminal

2. **Navigate to Project Directory**
   ```bash
   cd c:\AI-Skill-Gap-Analyzer
   ```

3. **Install Required Packages**
   ```bash
   pip install flask
   ```
   
   Or install from requirements.txt:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Application**
   ```bash
   python app.py
   ```

5. **Open in Browser**
   - Open your web browser
   - Go to: `http://localhost:5000` or `http://127.0.0.1:5000`

6. **Stop the Server**
   - Press `Ctrl + C` in the terminal

## 📁 Project Structure

```
AI-Skill-Gap-Analyzer/
│
├── app.py                  # Flask backend (main application)
├── requirements.txt        # Python dependencies
│
├── data/
│   ├── skills.json        # Job roles and required skills
│   └── courses.json       # Course recommendations
│
├── templates/
│   └── index.html         # Frontend HTML template
│
└── static/
    └── style.css          # CSS styling
```

## 💡 How to Use

1. **Select Job Role**: Choose your target career from the dropdown
2. **Enter Skills**: Type your current skills separated by commas
   - Example: `Python, SQL, JavaScript, HTML, CSS`
3. **Click Analyze**: Get instant analysis of your skill gaps
4. **View Results**:
   - Skill match percentage with visual progress bar
   - List of matched skills (what you already have)
   - List of missing skills (what you need to learn)
   - Personalized learning roadmap
   - Recommended courses with links
   - Career tips for your chosen role

## 🎨 Features Explained

### Skill Match Percentage
- Shows how well your skills align with job requirements
- Visual circular progress indicator
- Color-coded progress bar

### Learning Roadmap
- Step-by-step guide to acquire missing skills
- Prioritized learning path
- Clear action items

### Course Recommendations
- Top courses from Coursera, Udemy, freeCodeCamp
- Includes duration, difficulty level, and platform
- Direct links to course pages

### Career Tips
- Professional advice specific to each job role
- Industry best practices
- Portfolio building suggestions

## 🛠️ Technologies Used

- **Backend**: Python Flask
- **Frontend**: HTML5, CSS3, JavaScript
- **Data Format**: JSON
- **Design**: Responsive CSS with animations

## 📊 Dataset Information

### skills.json
Contains required skills for 7 different job roles with detailed roadmaps including:
- Skill duration estimates
- Difficulty levels
- Learning resources
- Key topics to cover

### courses.json
Contains 200+ curated courses covering:
- Programming languages
- Frameworks and tools
- Data science and ML
- Cloud and DevOps
- Cybersecurity
- Mobile development

## 🎓 Perfect for

- College students planning their career
- Job seekers identifying skill gaps
- Career changers exploring new fields
- Anyone wanting to upskill systematically

## 📝 Code Comments

All code files include detailed comments explaining:
- What each function does
- How data flows through the application
- Logic behind calculations
- UI/UX design decisions

## 🌟 Demo Tips

For impressive college project demonstration:
1. Start with a job role that has many skills (e.g., ML Engineer)
2. Enter only 2-3 skills to show significant gap analysis
3. Highlight the visual percentage indicator
4. Show the detailed course recommendations
5. Explain the career tips feature
6. Demonstrate the reset functionality
7. Show responsive design on mobile (resize browser)

## 🔧 Customization

You can easily customize:
- Add more job roles in `skills.json`
- Add more courses in `courses.json`
- Modify career tips in `app.py`
- Change colors and styling in `style.css`
- Adjust UI layout in `index.html`

## 📞 Troubleshooting

**Issue**: Port already in use
- **Solution**: Change port in app.py: `app.run(debug=True, port=5001)`

**Issue**: Module not found error
- **Solution**: Install Flask: `pip install flask`

**Issue**: Template not found
- **Solution**: Ensure templates folder exists with index.html

**Issue**: Static files not loading
- **Solution**: Check static folder contains style.css

## 🎉 Success!

Your AI Skill Gap Analyzer is now running! Enter your skills and discover your learning path.

---

**Made with ❤️ for Students | AI Skill Gap Analyzer**
