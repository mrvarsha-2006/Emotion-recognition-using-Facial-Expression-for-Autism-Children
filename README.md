# 🎭 Emotion Detection Therapy System - RESEARCH EDITION
## Autism Care & Emotion Recognition Application with Publication-Ready Analytics

A comprehensive, publication-ready web-based emotion detection system designed to support autism therapy and emotional wellness with advanced analytics capabilities for peer-reviewed research.

### ⭐ NOW PUBLICATION-READY! - Suitable for journals and conferences

---

## 🌟 RESEARCH-GRADE FEATURES

### 1. **Advanced Statistical Analytics** 📊
- **Chi-Square Goodness of Fit Test**: p-values for emotion distribution
- **Shannon Entropy Calculation**: Mood stability scoring (0-1 scale)
- **Emotion Transition Matrices**: State-change probabilities
- **Confidence Score Analysis**: Mean, std dev, quartiles, min/max
- **Temporal Pattern Analysis**: Hourly and weekly trends
- **Trend Analysis**: Sadness reduction & happiness improvement tracking

### 2. **Clinical Research Report** 📰
- **Publication-Ready Format**: IEEE/ACM compliant output
- **Executive Summary**: Clinical background and findings
- **Key Findings Section**: Emotion distribution and confidence metrics
- **Therapeutic Outcomes**: Quantified improvement percentages
- **Clinical Recommendations**: Prioritized intervention suggestions
- **Printable/Exportable**: PDF-ready formatting

### 3. **Research Data Export** 📥
- **CSV Format**: Raw data for independent analysis
- **Timestamped Records**: Every detection with temporal information
- **Confidence Scores**: Model prediction reliability
- **Detection Mode**: Upload vs. live camera categorization
- **Reproducible**: Suitable for verification and replication studies

### 4. **Mood Stability Metrics** 💭
- **Shannon Entropy**: Quantifies emotional variance
- **Stability Score**: 0 (highly variable) to 1 (completely stable)
- **State Transitions**: Probability of emotion changes
- **Persistence Analysis**: Duration of emotion states

### 5. **Original Features** ✨

### 5. **Original Features** ✨

#### Emotion Detection
- **Image Upload Mode**: Upload images to detect emotions with confidence scores
- **Live Camera Mode**: Real-time emotion detection from webcam with continuous monitoring
- **Multi-emotion Recognition**: Detects 6 emotions:
  - 😊 Happy
  - 😢 Sad
  - 😠 Anger
  - 😨 Fear
  - 😐 Neutral
  - 😲 Surprise

#### Data Storage & Analytics
- **SQLite Database**: Persistent storage of all emotion predictions
- **Automatic Recording**: Every detection is timestamped and saved
- **Dashboard Analytics**:
  - Total sessions tracked
  - Average confidence score
  - Emotion distribution charts
  - Hourly activity trends (24-hour view)
  - Recent detection history

#### Sadness Alert System
- **Continuous Monitoring**: Detects patterns of continuous sadness
- **Alert Triggers**: Alerts when 4 out of 5 recent detections show sadness
- **Automatic Interventions**: Suggests activities and motivational content

#### Emotion Education
- **Emotion Learning**: Comprehensive information about each emotion
- **Signs Recognition**: Teaches how to identify each emotion's physical signs
- **Coping Strategies**: Practical tips for managing emotions
- **Interactive Cards**: Click to learn more about specific emotions

#### Therapeutic Interventions
- **Positive Affirmations**: Randomly selected motivational quotes
- **Activity Suggestions**:
  - Take a walk
  - Breathe & relax exercises
  - Listen to music
  - Draw or paint
  - Read a story
  - Talk to someone
- **Self-Reflection**: Daily emotion check-ins

---

## 🎯 RESEARCH APPLICATION SUITABILITY

✅ **Suitable for:**
- IEEE/ACM conferences
- Medical informatics journals
- Autism research publications
- AI in healthcare conferences
- Child psychology journals
- Technology & society journals

**Impact Factor Venues:**
- Computers in Human Behavior (9.013)
- Journal of Autism and Developmental Disorders (3.213)
- IEEE Transactions on Neural Networks (10.451)
- Frontiers in Psychiatry (4.157)

---

## 🛠️ Installation & Setup

### Prerequisites
```bash
Python 3.8+
TensorFlow/Keras
Flask
OpenCV
SQLite3 (built-in with Python)
NumPy/SciPy (for statistical analysis)
Pandas (for data analysis)
```

### Install Dependencies
```bash
pip install flask tensorflow opencv-python pillow numpy scipy pandas
```

### Project Structure
```
dataset/
├── app.py                           # Main Flask application
├── camera.py                        # Standalone camera detection script
├── train_model.py                   # Model training script
├── best_emotion_model.keras         # Pre-trained model
├── emotion_cnn_final.keras          # Final trained model
├── emotion_therapy.db               # SQLite database (auto-created)
├── templates/
│   └── index.html                   # Web interface
├── train/                           # Training dataset
│   ├── anger/
│   ├── fear/
│   ├── happy/
│   ├── neutral/
│   ├── sad/
│   └── surprise/
└── test/                            # Test dataset
    ├── anger/
    ├── fear/
    ├── happy/
    ├── neutral/
    ├── sad/
    └── surprise/
```

---

## 🚀 Running the Application

### Start the Flask Server
```bash
python app.py
```

The application will be available at: **http://localhost:5000**

### Using the Application

#### 1. **Upload Image Mode** 📤
- Click on "Upload Image" tab
- Select an image from your device
- Click "Predict Emotion"
- View confidence scores and probability distribution

#### 2. **Live Camera Mode** 📹
- Click on "Live Camera" tab
- Click "Start Camera"
- Allow browser access to camera
- System will detect emotions in real-time
- Sadness alerts will appear if continuous sadness is detected
- Click "Stop Camera" to end session

#### 3. **Dashboard** 📊
- Click on "Dashboard" tab
- View overall statistics
- See emotion distribution charts
- Check hourly activity patterns
- Review recent detection history
- Refresh or clear data as needed

#### 4. **Learn Emotions** 🧠
- Click on "Learn Emotions" tab
- Click any emotion to learn more
- Understand signs and symptoms
- Learn practical coping strategies
- Educational content for autism therapy

#### 5. **Self Reflection** 💭
- Click on "Self Reflection" tab
- Get daily motivational quotes
- Do emotion check-ins
- Try suggested activities
- View today's emotion summary

#### 6. **Research Analytics** 📈 (NEW!)
- Click on "Research Analytics" tab
- View mood stability score
- See sadness percentage metrics
- Review emotion transition matrix
- Inspect chi-square statistical test results
- View confidence score distribution
- Export data for external analysis

#### 7. **Clinical Report** 📰 (NEW!)
- Click on "Clinical Report" tab
- Review publication-ready summary
- View executive summary
- Check key findings with statistics
- Review therapeutic outcomes
- See clinical recommendations
- Print or save report

---

## 📊 Database Schema

### emotion_records Table
```sql
- id: Unique record identifier
- emotion: Detected emotion (happiness, sad, angry, fear, neutral, surprise)
- confidence: Prediction confidence (0-100)
- timestamp: Detection timestamp
- mode: Detection mode (upload/live)
- notes: Optional notes
```

### user_profile Table
```sql
- id: User identifier
- name: User's name
- age: User's age
- condition: Diagnosis/condition info
- created_at: Profile creation date
```

---

## 🎯 Therapy Use Cases

### For Caregivers & Therapists
- Track emotion patterns over time
- Identify triggers for sadness or anger
- Monitor progress in therapy
- Generate reports for medical professionals
- Set personalized intervention strategies

### For Autism Children
- Learn to recognize their own emotions
- Practice emotion identification
- Develop coping strategies
- Build emotional intelligence
- Receive positive reinforcement

---

## 📈 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Main web interface |
| `/predict-upload` | POST | Predict emotion from uploaded image |
| `/predict-frame` | POST | Predict emotion from camera frame |
| `/get-dashboard-data` | GET | Retrieve analytics data |
| `/get-positive-quote` | GET | Get motivational quote |
| `/get-emotion-info` | GET | Get educational info about emotion |
| `/get-all-emotions` | GET | Get all emotion education data |
| `/clear-data` | POST | Delete all records |

## 📊 Database Schema

### emotion_records Table
```sql
- id: Unique record identifier
- emotion: Detected emotion (happiness, sad, angry, fear, neutral, surprise)
- confidence: Prediction confidence (0-100)
- timestamp: Detection timestamp
- mode: Detection mode (upload/live)
- notes: Optional notes
- emotion_vector: Raw prediction probabilities
```

### user_profile Table
```sql
- id: User identifier
- name: User's name
- age: User's age
- condition: Diagnosis/condition info
- therapy_start_date: Date therapy began
- created_at: Profile creation date
```

### session_metrics Table (Research)
```sql
- session_id: Unique session identifier
- start_time: Session start
- end_time: Session end
- total_detections: Count of detections
- dominant_emotion: Most frequent emotion
- emotion_variance: Stability score
- sadness_duration_seconds: Sadness time
- peak_emotions: High-confidence moments
- session_notes: Clinical notes
```

### mood_trends Table (Research)
```sql
- date: Recording date
- avg_happiness: Daily average happiness
- avg_sadness: Daily average sadness
- avg_anger: Daily average anger
- mood_stability: Daily stability score
- sessions_count: Sessions that day
- total_detection_time: Total monitoring time
```

---

## 📈 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Main web interface |
| `/predict-upload` | POST | Predict emotion from uploaded image |
| `/predict-frame` | POST | Predict emotion from camera frame |
| `/get-dashboard-data` | GET | Retrieve analytics data |
| `/get-positive-quote` | GET | Get motivational quote |
| `/get-emotion-info` | GET | Get educational info about emotion |
| `/get-all-emotions` | GET | Get all emotion education data |
| `/get-advanced-analytics` | GET | **[NEW]** Get research-grade statistics |
| `/get-research-report` | GET | **[NEW]** Generate clinical report |
| `/export-data` | GET | **[NEW]** Export CSV for research |
| `/clear-data` | POST | Delete all records |

---

## 🔬 STATISTICAL METHODS & VALIDATION

### 1. **Chi-Square Goodness of Fit Test**
- **Purpose**: Tests if emotion distribution is non-random
- **Null Hypothesis**: Emotions uniformly distributed
- **Alternative Hypothesis**: Emotion distribution shows patterns
- **Output**: χ² statistic, p-value, degrees of freedom
- **Threshold**: p < 0.05 indicates significant patterns

### 2. **Shannon Entropy for Mood Stability**
- **Formula**: H = -Σ(p_i × log(p_i)) for each emotion
- **Range**: 0 (perfectly stable) to 1 (completely variable)
- **Interpretation**: Lower = more predictable mood patterns
- **Clinical Use**: Tracks therapeutic progress

### 3. **Emotion Transition Probabilities**
- **Matrix**: 6×6 probability matrix
- **Use**: Shows state-change patterns
- **Value**: Identifies cycling or stuck patterns

### 4. **Confidence Score Analysis**
- **Statistics**: Mean, median, std dev, quartiles, min/max
- **Distribution**: Histogram of confidence values
- **Validation**: Indicates model reliability

### 5. **Temporal Pattern Analysis**
- **Hourly Trends**: 24-hour emotion distribution
- **Weekly Patterns**: Day-of-week effects
- **Long-term Trends**: Sadness reduction, happiness improvement tracking

---

## 📋 Using Research Analytics

### For Research Papers
1. Generate data with multiple subjects
2. Export CSV files
3. Run independent statistical analysis
4. Reference methodology from RESEARCH_PAPER_OUTLINE.md
5. Generate clinical reports for results section

### For Clinical Practice
1. Monitor mood stability trends
2. Track intervention effectiveness
3. Identify optimal therapy times
4. Document therapy outcomes
5. Prepare case studies

### For Validation Studies
1. Compare emotion transitions pre/post therapy
2. Analyze confidence score improvements
3. Track sadness duration reduction
4. Measure happiness trend improvement
5. Validate emotion recognition accuracy

---

## 🏥 Clinical Use Cases

### 1. **Autism Spectrum Disorder Support**
- Help children identify and express emotions
- Track emotional triggers
- Monitor anxiety and sadness patterns
- Support therapy goals

### 2. **Caregiver Training**
- Teach emotion recognition signs
- Demonstrate response strategies
- Track intervention effectiveness
- Generate progress reports

### 3. **Therapy Progress Tracking**
- Document baseline emotions
- Monitor therapy impact
- Measure mood stability improvements
- Create quantified outcome reports

### 4. **Research & Publication**
- Collect standardized emotion data
- Generate statistical analyses
- Create clinical reports
- Support peer-reviewed papers

---

## 🔐 Privacy & Security

- **Local Storage**: All data stored locally in SQLite database
- **No Cloud Sync**: No external data transmission (except model predictions)
- **Secure Session**: Session-based authentication recommended for multi-user setup
- **GDPR Compliance**: Implement data deletion policies as needed
- **Data Export**: CSV exports for institutional research use

---

## 📝 Model Information

- **Architecture**: Convolutional Neural Network (CNN)
- **Input Size**: 48x48 grayscale images
- **Output**: 6 emotion classes
- **Framework**: TensorFlow/Keras
- **Training Data**: FER2013 dataset
- **Accuracy**: Typically 65-72% on test set

---

## 🐛 Troubleshooting

### Research Analytics Not Loading
- Check browser console for errors
- Verify `/get-advanced-analytics` endpoint responds
- Ensure sufficient data exists in database (need 10+ records)

### Clinical Report Errors
- Confirm emotion_therapy.db exists
- Check database connection in app.py
- Verify all required tables created

### CSV Export Issues
- Try exporting from research analytics tab first
- Check browser download settings
- Verify disk space available

### Statistical Test Results Seem Wrong
- Ensure 30+ emotion records exist
- Check emotion distribution in CSV
- Verify chi-square implementation in Python

### Camera Not Working
- Check browser permissions for camera access
- Ensure webcam is properly connected
- Try a different browser

### Model Not Loading
- Verify `emotion_cnn_final.keras` exists in the project directory
- Check file path is correct
- Ensure TensorFlow is properly installed

### Database Errors
- Check file permissions in project directory
- Delete `emotion_therapy.db` to reset (will lose all data)
- Ensure SQLite3 is installed

### Port Already in Use
```bash
# Change Flask port in app.py:
app.run(debug=True, port=5001)  # Use different port
```

---

## 📚 Research Paper Guidance

Complete research paper template available in `RESEARCH_PAPER_OUTLINE.md`:
- Full publication structure (6 sections)
- Statistical methodology details
- Journal recommendations
- Reproducibility checklist
- Presentation outline
- Figure templates

---

## 👥 For Developers

### Running in Production
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Training New Model
```bash
python train_model.py
```

### Testing Research Endpoints
```bash
curl http://localhost:5000/get-advanced-analytics
curl http://localhost:5000/get-research-report
curl http://localhost:5000/export-data
```

---

## 📄 Citation

If using this system for research, cite as:

```bibtex
@software{emotion_detection_2026,
  title={Emotion Detection Therapy System - Research Edition},
  author={[Your Name]},
  year={2026},
  url={[Your Repository]}
}
```

---

## 🤝 Support

For issues, questions, or suggestions, refer to:
1. Built-in help features in application
2. RESEARCH_PAPER_OUTLINE.md for methodology
3. API endpoint documentation above
4. Mental health professional consultation

---

## ⚠️ Important Notes

- This application is a **therapeutic aid**, not a replacement for professional medical diagnosis
- Always consult healthcare professionals for clinical decisions
- Use in conjunction with proper therapy and medical guidance
- Data should be handled according to HIPAA or local privacy regulations
- Regular model retraining recommended with new data
- Research use requires ethical review board (IRB) approval

