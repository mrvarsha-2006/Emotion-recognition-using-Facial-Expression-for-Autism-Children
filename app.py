from flask import Flask, render_template, request, jsonify, send_file
import cv2
import numpy as np
from tensorflow.keras.models import load_model
import base64
from io import BytesIO
from PIL import Image
import sqlite3
from datetime import datetime, timedelta
import json
from collections import Counter
from scipy import stats
from scipy.signal import find_peaks
import csv
from pathlib import Path

app = Flask(__name__)

# Load CNN model safely
try:
    model = load_model('emotion_cnn_final.keras')
    print("✅ Model loaded successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    print("⚠️  App running but predictions will fail. Train model first: python train_model.py")
    model = None

# Define emotion labels
emotion_labels = ['anger', 'fear', 'happy', 'neutral', 'sad', 'surprise']

# Database setup
DATABASE = 'emotion_therapy.db'

def init_db():
    """Initialize database with emotion records table and research tables"""
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS emotion_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emotion TEXT NOT NULL,
            confidence REAL NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            mode TEXT,
            notes TEXT,
            emotion_vector TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS user_profile (
            id INTEGER PRIMARY KEY,
            name TEXT,
            age INTEGER,
            condition TEXT,
            therapy_start_date DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS session_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT UNIQUE,
            start_time DATETIME,
            end_time DATETIME,
            total_detections INTEGER,
            dominant_emotion TEXT,
            emotion_variance REAL,
            sadness_duration_seconds INTEGER,
            peak_emotions TEXT,
            session_notes TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS therapeutic_interventions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            intervention_type TEXT,
            emotion_before TEXT,
            emotion_after TEXT,
            confidence_before REAL,
            confidence_after REAL,
            effectiveness_score REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS mood_trends (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE UNIQUE,
            avg_happiness REAL,
            avg_sadness REAL,
            avg_anger REAL,
            mood_stability REAL,
            sessions_count INTEGER,
            total_detection_time INTEGER
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS child_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            age INTEGER,
            diagnosis TEXT,
            preferred_color TEXT DEFAULT '#667eea',
            therapy_start_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            sensory_sensitivity INTEGER DEFAULT 5,
            preferred_pace TEXT DEFAULT 'normal',
            favorite_activities TEXT,
            is_active INTEGER DEFAULT 1
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS coping_strategies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER,
            emotion TEXT NOT NULL,
            strategy TEXT NOT NULL,
            description TEXT,
            duration_seconds INTEGER DEFAULT 300,
            effectiveness_rating REAL DEFAULT 0,
            times_used INTEGER DEFAULT 0,
            FOREIGN KEY(child_id) REFERENCES child_profiles(id)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER,
            achievement_type TEXT,
            earned_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            reward_points INTEGER,
            description TEXT,
            FOREIGN KEY(child_id) REFERENCES child_profiles(id)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS therapist_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            child_id INTEGER,
            alert_type TEXT,
            emotion_detected TEXT,
            severity TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            acknowledged INTEGER DEFAULT 0,
            FOREIGN KEY(child_id) REFERENCES child_profiles(id)
        )
    ''')
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# ============= MAIN ROUTE =============
@app.route('/')
def home():
    """Serve the main page"""
    return render_template('index.html')

# Positive quotes and affirmations
POSITIVE_QUOTES = [
    "You are amazing! 🌟",
    "Every moment is a new chance to smile! 😊",
    "Your feelings are valid and important! 💙",
    "You are braver than you believe! 💪",
    "Happiness is on the way! 🌈",
    "You make a difference! ✨",
    "Your smile brightens the world! 😄",
    "You are loved and appreciated! ❤️",
    "Today is a beautiful day! 🌞",
    "You are doing great! 👏",
    "Believe in yourself! 🎯",
    "Kindness starts with you! 🤝",
    "You are stronger than you think! 🦁",
    "Spread joy and love! 💝",
    "Every day is a fresh start! 🌅"
]

# Emotion education content
EMOTION_EDUCATION = {
    'happy': {
        'description': 'A feeling of pleasure, joy, and contentment',
        'signs': ['Smiling', 'Laughing', 'Feeling energetic', 'Wanting to share with others'],
        'tips': ['Think about good memories', 'Do activities you enjoy', 'Spend time with loved ones', 'Help someone else']
    },
    'sad': {
        'description': 'A feeling of sorrow, grief, or unhappiness',
        'signs': ['Crying', 'Feeling tired', 'Not interested in activities', 'Wanting to be alone'],
        'tips': ['Talk to someone you trust', 'Do something you enjoy', 'Go outside and get fresh air', 'Be kind to yourself']
    },
    'angry': {
        'description': 'A strong feeling of annoyance, displeasure, or antagonism',
        'signs': ['Red face', 'Clenched fists', 'Raised voice', 'Wanting to argue'],
        'tips': ['Take deep breaths', 'Count to 10', 'Step away from the situation', 'Do physical activity']
    },
    'fear': {
        'description': 'A feeling of being afraid or anxious about something',
        'signs': ['Rapid heartbeat', 'Sweating', 'Trembling', 'Avoiding situations'],
        'tips': ['Face the fear gradually', 'Take deep breaths', 'Talk about your fears', 'Remember past successes']
    },
    'neutral': {
        'description': 'A calm, peaceful state without strong emotions',
        'signs': ['Relaxed expression', 'Normal activities', 'Peaceful feeling', 'Balanced mood'],
        'tips': ['Meditate or relax', 'Enjoy quiet time', 'Practice mindfulness', 'Do calming activities']
    },
    'surprise': {
        'description': 'A sudden feeling when something unexpected happens',
        'signs': ['Wide eyes', 'Raised eyebrows', 'Excitement or caution', 'Quick reaction'],
        'tips': ['Take a moment to process', 'Explore the new thing', 'Stay curious', 'Share your experience']
    }
}

@app.route('/predict-upload', methods=['POST'])
def predict_upload():
    """Handle image upload prediction"""
    try:
        if model is None:
            return jsonify({'success': False, 'error': 'Model not loaded. Please train the model first.'})
        
        file = request.files['file']
        
        # Read image
        img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_GRAYSCALE)
        img = cv2.resize(img, (48,48))
        img = img / 255.0
        
        # CNN needs 4D input
        img = np.reshape(img, (1,48,48,1))
        
        # Predict
        pred = model.predict(img, verbose=0)
        emotion = emotion_labels[np.argmax(pred)]
        confidence = float(np.max(pred)) * 100
        
        # Store in database
        store_emotion_record(emotion, confidence, 'upload')
        
        # Check for continuous sadness
        alert = check_sadness_alert()
        
        return jsonify({
            'success': True,
            'emotion': emotion,
            'confidence': round(confidence, 2),
            'probabilities': {label: round(float(prob)*100, 2) for label, prob in zip(emotion_labels, pred[0])},
            'sadness_alert': alert
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/predict-frame', methods=['POST'])
def predict_frame():
    """Handle live camera frame prediction"""
    try:
        if model is None:
            return jsonify({'success': False, 'error': 'Model not loaded. Please train the model first.'})
        
        data = request.json
        img_data = data['image'].split(',')[1]  # Remove 'data:image/png;base64,'
        
        # Decode base64 image
        img_bytes = base64.b64decode(img_data)
        img = Image.open(BytesIO(img_bytes)).convert('L')  # Convert to grayscale
        
        # Resize and normalize
        img = np.array(img.resize((48, 48))) / 255.0
        
        # CNN needs 4D input
        img = np.reshape(img, (1,48,48,1))
        
        # Predict
        pred = model.predict(img, verbose=0)
        emotion = emotion_labels[np.argmax(pred)]
        confidence = float(np.max(pred)) * 100
        
        # Store in database
        store_emotion_record(emotion, confidence, 'live')
        
        # Check for continuous sadness
        alert = check_sadness_alert()
        
        return jsonify({
            'success': True,
            'emotion': emotion,
            'confidence': round(confidence, 2),
            'sadness_alert': alert
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

def store_emotion_record(emotion, confidence, mode):
    """Store emotion record in database"""
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute('''
            INSERT INTO emotion_records (emotion, confidence, mode)
            VALUES (?, ?, ?)
        ''', (emotion, confidence, mode))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error storing emotion record: {e}")

def check_sadness_alert():
    """Check if sadness detected in last 5 minutes (continuous sadness alert)"""
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        # Get records from last 5 minutes
        five_min_ago = datetime.now() - timedelta(minutes=5)
        c.execute('''
            SELECT emotion FROM emotion_records 
            WHERE timestamp > ? 
            ORDER BY timestamp DESC LIMIT 10
        ''', (five_min_ago.strftime('%Y-%m-%d %H:%M:%S'),))
        
        records = c.fetchall()
        conn.close()
        
        if len(records) >= 5:
            sad_count = sum(1 for r in records if r[0] == 'sad')
            if sad_count >= 4:  # 4 out of 5 recent detections are sad
                return True
        return False
    except Exception as e:
        print(f"Error checking sadness alert: {e}")
        return False

@app.route('/get-dashboard-data', methods=['GET'])
def get_dashboard_data():
    """Get analytics data for dashboard"""
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        # Get total records
        c.execute('SELECT COUNT(*) FROM emotion_records')
        total = c.fetchone()[0]
        
        # Get emotion distribution
        c.execute('''
            SELECT emotion, COUNT(*) as count 
            FROM emotion_records 
            GROUP BY emotion 
            ORDER BY count DESC
        ''')
        emotion_dist = {row[0]: row[1] for row in c.fetchall()}
        
        # Get records from last 24 hours
        time_24h_ago = datetime.now() - timedelta(hours=24)
        c.execute('''
            SELECT emotion, timestamp 
            FROM emotion_records 
            WHERE timestamp > ? 
            ORDER BY timestamp DESC
        ''', (time_24h_ago.strftime('%Y-%m-%d %H:%M:%S'),))
        recent_records = c.fetchall()
        
        # Get emotions by hour (last 24h)
        hourly_data = {}
        for emotion, timestamp in recent_records:
            try:
                dt = datetime.fromisoformat(timestamp)
                hour = dt.strftime('%H:00')
                if hour not in hourly_data:
                    hourly_data[hour] = Counter()
                hourly_data[hour][emotion] += 1
            except:
                pass
        
        # Get average confidence
        c.execute('SELECT AVG(confidence) FROM emotion_records')
        avg_confidence = c.fetchone()[0] or 0
        
        conn.close()
        
        return jsonify({
            'success': True,
            'total_records': total,
            'emotion_distribution': emotion_dist,
            'hourly_data': hourly_data,
            'average_confidence': round(avg_confidence, 2),
            'recent_records': recent_records[-20:]  # Last 20 records
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get-positive-quote', methods=['GET'])
def get_positive_quote():
    """Get a random positive quote"""
    import random
    quote = random.choice(POSITIVE_QUOTES)
    return jsonify({'quote': quote})

@app.route('/get-emotion-info', methods=['GET'])
def get_emotion_info():
    """Get educational info about emotions"""
    emotion = request.args.get('emotion', 'happy').lower()
    
    if emotion in EMOTION_EDUCATION:
        return jsonify({
            'success': True,
            'emotion': emotion,
            'info': EMOTION_EDUCATION[emotion]
        })
    return jsonify({'success': False, 'error': 'Emotion not found'})

@app.route('/get-all-emotions', methods=['GET'])
def get_all_emotions():
    """Get all emotion education data"""
    return jsonify({
        'success': True,
        'emotions': EMOTION_EDUCATION
    })

@app.route('/clear-data', methods=['POST'])
def clear_data():
    """Clear all emotion records (admin function)"""
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute('DELETE FROM emotion_records')
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'All data cleared'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# ============= ADVANCED ANALYTICS FOR RESEARCH =============

@app.route('/get-advanced-analytics', methods=['GET'])
def get_advanced_analytics():
    """Get advanced ML-based analytics for research and publication"""
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        # Get all records
        c.execute('SELECT emotion, confidence, timestamp FROM emotion_records ORDER BY timestamp')
        records = c.fetchall()
        
        if not records:
            return jsonify({'success': False, 'error': 'No data available'})
        
        emotions = [r[0] for r in records]
        confidences = [r[1] for r in records]
        
        # Calculate advanced metrics
        analytics = {
            'total_sessions': len(records),
            'emotion_frequency': dict(Counter(emotions)),
            
            # Statistical measures
            'confidence_stats': {
                'mean': round(np.mean(confidences), 3),
                'std_dev': round(np.std(confidences), 3),
                'median': round(np.median(confidences), 3),
                'min': round(np.min(confidences), 3),
                'max': round(np.max(confidences), 3),
                'variance': round(np.var(confidences), 3)
            },
            
            # Emotion distribution (normalized)
            'emotion_distribution_normalized': {
                emotion: round(emotions.count(emotion) / len(emotions), 3) 
                for emotion in set(emotions)
            },
            
            # Mood stability (lower = more stable)
            'mood_stability_score': calculate_mood_stability(emotions),
            
            # Sadness persistence
            'sadness_metrics': calculate_sadness_metrics(records),
            
            # Emotion transitions (state changes)
            'emotion_transitions': analyze_emotion_transitions(emotions),
            
            # Temporal patterns
            'hourly_patterns': analyze_hourly_patterns(records),
            'weekly_patterns': analyze_weekly_patterns(records),
            
            # Statistical tests
            'mood_distribution_test': mood_distribution_statistical_test(emotions)
        }
        
        conn.close()
        return jsonify({'success': True, 'analytics': analytics})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

def calculate_mood_stability(emotions):
    """Calculate mood stability score (Shannon entropy normalized)"""
    if not emotions:
        return 0
    
    emotion_counts = Counter(emotions)
    total = len(emotions)
    
    # Shannon entropy (higher = more unstable)
    entropy = 0
    for count in emotion_counts.values():
        p = count / total
        if p > 0:
            entropy -= p * np.log2(p)
    
    # Normalize to 0-1 (0 = stable, 1 = unstable)
    max_entropy = np.log2(len(emotion_counts))
    stability_score = 1 - (entropy / max_entropy if max_entropy > 0 else 0)
    return round(float(stability_score), 3)

def calculate_sadness_metrics(records):
    """Calculate detailed sadness metrics"""
    sad_records = [r for r in records if r[0] == 'sad']
    
    if not sad_records:
        return {'sadness_percentage': 0, 'peak_sadness_streak': 0}
    
    sadness_pct = round(len(sad_records) / len(records) * 100, 2)
    
    # Find longest consecutive sadness streak
    max_streak = 0
    current_streak = 0
    for emotion, _, _ in records:
        if emotion == 'sad':
            current_streak += 1
            max_streak = max(max_streak, current_streak)
        else:
            current_streak = 0
    
    return {
        'sadness_percentage': sadness_pct,
        'peak_sadness_streak': max_streak,
        'average_sadness_confidence': round(np.mean([r[1] for r in sad_records]), 3) if sad_records else 0
    }

def analyze_emotion_transitions(emotions):
    """Analyze state transitions between emotions"""
    transitions = {}
    for i in range(len(emotions) - 1):
        current = emotions[i]
        next_emotion = emotions[i + 1]
        
        if current not in transitions:
            transitions[current] = {}
        if next_emotion not in transitions[current]:
            transitions[current][next_emotion] = 0
        
        transitions[current][next_emotion] += 1
    
    # Convert to percentages
    for emotion in transitions:
        total = sum(transitions[emotion].values())
        for target in transitions[emotion]:
            transitions[emotion][target] = round(transitions[emotion][target] / total, 3)
    
    return transitions

def analyze_hourly_patterns(records):
    """Analyze hourly emotion patterns"""
    hourly_data = {}
    for emotion, confidence, timestamp in records:
        try:
            dt = datetime.fromisoformat(timestamp)
            hour = dt.strftime('%H')
            
            if hour not in hourly_data:
                hourly_data[hour] = {'emotions': [], 'confidences': []}
            
            hourly_data[hour]['emotions'].append(emotion)
            hourly_data[hour]['confidences'].append(confidence)
        except:
            pass
    
    # Calculate statistics per hour
    hourly_stats = {}
    for hour, data in hourly_data.items():
        hourly_stats[hour] = {
            'dominant_emotion': Counter(data['emotions']).most_common(1)[0][0] if data['emotions'] else 'N/A',
            'avg_confidence': round(np.mean(data['confidences']), 3),
            'detection_count': len(data['emotions'])
        }
    
    return hourly_stats

def analyze_weekly_patterns(records):
    """Analyze weekly emotion patterns"""
    weekly_data = {}
    day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    for emotion, confidence, timestamp in records:
        try:
            dt = datetime.fromisoformat(timestamp)
            day_name = day_names[dt.weekday()]
            
            if day_name not in weekly_data:
                weekly_data[day_name] = {'emotions': [], 'confidences': []}
            
            weekly_data[day_name]['emotions'].append(emotion)
            weekly_data[day_name]['confidences'].append(confidence)
        except:
            pass
    
    weekly_stats = {}
    for day, data in weekly_data.items():
        if data['emotions']:
            weekly_stats[day] = {
                'dominant_emotion': Counter(data['emotions']).most_common(1)[0][0],
                'avg_confidence': round(np.mean(data['confidences']), 3),
                'detection_count': len(data['emotions'])
            }
    
    return weekly_stats

def mood_distribution_statistical_test(emotions):
    """Perform chi-square test on emotion distribution"""
    emotion_counts = Counter(emotions)
    observed = list(emotion_counts.values())
    expected = [len(emotions) / len(emotion_counts)] * len(emotion_counts)
    
    chi2, p_value = stats.chisquare(observed, expected)
    
    return {
        'test': 'chi_square_goodness_of_fit',
        'chi_squared_statistic': round(float(chi2), 3),
        'p_value': round(float(p_value), 6),
        'interpretation': 'Emotions are uniformly distributed' if p_value > 0.05 else 'Emotions show non-random patterns'
    }

@app.route('/get-research-report', methods=['GET'])
def get_research_report():
    """Generate comprehensive research report"""
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        # Get all data
        c.execute('SELECT emotion, confidence, timestamp FROM emotion_records ORDER BY timestamp')
        records = c.fetchall()
        
        if not records:
            return jsonify({'success': False, 'error': 'No data for report'})
        
        emotions = [r[0] for r in records]
        confidences = [r[1] for r in records]
        
        # Generate report
        report = {
            'title': 'Emotion Detection Therapy - Clinical Research Report',
            'generated_at': datetime.now().isoformat(),
            'data_summary': {
                'total_detections': len(records),
                'study_duration_days': (datetime.fromisoformat(records[-1][2]) - datetime.fromisoformat(records[0][2])).days + 1,
                'first_detection': records[0][2],
                'last_detection': records[-1][2]
            },
            'emotion_analysis': {
                'distribution': dict(Counter(emotions)),
                'dominant_emotion': Counter(emotions).most_common(1)[0][0],
            },
            'confidence_analysis': {
                'mean': round(np.mean(confidences), 3),
                'std_dev': round(np.std(confidences), 3),
                'median': round(np.median(confidences), 3),
                'q1': round(np.percentile(confidences, 25), 3),
                'q3': round(np.percentile(confidences, 75), 3)
            },
            'mood_stability': calculate_mood_stability(emotions),
            'therapeutic_outcomes': {
                'sadness_reduction_opportunity': analyze_sadness_trend(records),
                'positive_emotion_trend': analyze_happiness_trend(records)
            },
            'recommendations': generate_therapy_recommendations(emotions, records)
        }
        
        conn.close()
        return jsonify({'success': True, 'report': report})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

def analyze_sadness_trend(records):
    """Analyze sadness trend over time"""
    sad_records = [(i, r) for i, r in enumerate(records) if r[0] == 'sad']
    
    if len(sad_records) < 2:
        return {'trend': 'insufficient_data', 'value': 0}
    
    # Divide into early and late periods
    mid = len(sad_records) // 2
    early_period = [r[1][1] for r in sad_records[:mid]]  # confidence scores
    late_period = [r[1][1] for r in sad_records[mid:]]
    
    early_avg = np.mean(early_period) if early_period else 0
    late_avg = np.mean(late_period) if late_period else 0
    
    trend = 'improving' if late_avg < early_avg else 'declining'
    improvement = round((early_avg - late_avg) / early_avg * 100, 2) if early_avg > 0 else 0
    
    return {'trend': trend, 'improvement_percentage': improvement}

def analyze_happiness_trend(records):
    """Analyze happiness trend over time"""
    happy_records = [(i, r) for i, r in enumerate(records) if r[0] == 'happy']
    
    if len(happy_records) < 2:
        return {'trend': 'insufficient_data', 'value': 0}
    
    mid = len(happy_records) // 2
    early_period = [r[1][1] for r in happy_records[:mid]]
    late_period = [r[1][1] for r in happy_records[mid:]]
    
    early_avg = np.mean(early_period) if early_period else 0
    late_avg = np.mean(late_period) if late_period else 0
    
    trend = 'increasing' if late_avg > early_avg else 'decreasing'
    improvement = round((late_avg - early_avg) / early_avg * 100, 2) if early_avg > 0 else 0
    
    return {'trend': trend, 'improvement_percentage': improvement}

def generate_therapy_recommendations(emotions, records):
    """Generate personalized therapy recommendations"""
    recommendations = []
    
    # Analyze emotion patterns
    emotion_counts = Counter(emotions)
    total = len(emotions)
    
    sadness_pct = emotion_counts.get('sad', 0) / total * 100
    anger_pct = emotion_counts.get('anger', 0) / total * 100
    happiness_pct = emotion_counts.get('happy', 0) / total * 100
    
    if sadness_pct > 40:
        recommendations.append({
            'priority': 'high',
            'recommendation': 'Increased sadness detected. Consider more frequent intervention sessions.',
            'metric': f'{sadness_pct:.1f}% sadness detected'
        })
    
    if anger_pct > 30:
        recommendations.append({
            'priority': 'high',
            'recommendation': 'Anger regulation techniques recommended. Consider anger management activities.',
            'metric': f'{anger_pct:.1f}% anger detected'
        })
    
    if happiness_pct < 20:
        recommendations.append({
            'priority': 'medium',
            'recommendation': 'Low happiness levels. Increase positive reinforcement activities.',
            'metric': f'Only {happiness_pct:.1f}% happiness detected'
        })
    
    if happiness_pct > 50:
        recommendations.append({
            'priority': 'low',
            'recommendation': 'Excellent! High happiness levels. Maintain current therapeutic approach.',
            'metric': f'{happiness_pct:.1f}% happiness - Great progress!'
        })
    
    return recommendations

@app.route('/export-data', methods=['GET'])
def export_data():
    """Export emotion data as CSV for research"""
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        c.execute('SELECT emotion, confidence, timestamp, mode FROM emotion_records ORDER BY timestamp')
        records = c.fetchall()
        
        # Create CSV in memory
        output = BytesIO()
        text_stream = output.TextIOWrapper(encoding='utf-8', newline='')
        writer = csv.writer(text_stream)
        
        writer.writerow(['Emotion', 'Confidence', 'Timestamp', 'Detection_Mode'])
        for record in records:
            writer.writerow(record)
        
        text_stream.flush()
        output.seek(0)
        conn.close()
        
        return send_file(
            output,
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'emotion_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# ============= CHILD PROFILE MANAGEMENT =============
@app.route('/create-child-profile', methods=['POST'])
def create_child_profile():
    """Create a new child profile for therapy tracking"""
    try:
        data = request.json
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        c.execute('''
            INSERT INTO child_profiles (name, age, diagnosis, preferred_color, sensory_sensitivity, preferred_pace)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (data['name'], data.get('age'), data.get('diagnosis'), 
              data.get('preferred_color', '#667eea'), data.get('sensory_sensitivity', 5),
              data.get('preferred_pace', 'normal')))
        
        conn.commit()
        child_id = c.lastrowid
        conn.close()
        
        return jsonify({'success': True, 'child_id': child_id, 'message': f"Profile created for {data['name']}"})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get-child-profiles', methods=['GET'])
def get_child_profiles():
    """Get all active child profiles"""
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute('SELECT id, name, age, diagnosis, therapy_start_date FROM child_profiles WHERE is_active=1')
        profiles = [{'id': row[0], 'name': row[1], 'age': row[2], 'diagnosis': row[3], 'start_date': row[4]} 
                   for row in c.fetchall()]
        conn.close()
        return jsonify({'success': True, 'profiles': profiles})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# ============= COPING STRATEGIES =============
COPING_STRATEGIES_LIBRARY = {
    'angry': [
        {'name': '4-7-8 Breathing', 'description': 'Breathe in for 4 counts, hold for 7, exhale for 8', 'duration': 120},
        {'name': 'Progressive Muscle Relaxation', 'description': 'Tense and relax muscle groups', 'duration': 180},
        {'name': 'Take a Walk', 'description': 'Walk around calmly for fresh air', 'duration': 300},
        {'name': 'Count to 10', 'description': 'Slowly count from 1 to 10', 'duration': 30},
        {'name': 'Punch a Pillow', 'description': 'Safe way to release anger', 'duration': 60},
    ],
    'sad': [
        {'name': 'Favorite Music', 'description': 'Listen to uplifting songs', 'duration': 300},
        {'name': 'Call a Friend', 'description': 'Talk to someone you trust', 'duration': 600},
        {'name': 'Fun Activity', 'description': 'Do something you enjoy', 'duration': 600},
        {'name': 'Get Sunlight', 'description': 'Go outside for natural light', 'duration': 300},
        {'name': 'Hug Someone', 'description': 'Physical comfort', 'duration': 60},
    ],
    'fear': [
        {'name': 'Grounding Technique', 'description': '5 senses - identify 5 things you see, 4 you hear, etc', 'duration': 180},
        {'name': 'Safe Place Visualization', 'description': 'Imagine your safe, happy place', 'duration': 300},
        {'name': 'Talk About It', 'description': 'Share your fears with someone trusted', 'duration': 600},
        {'name': 'Deep Breathing', 'description': 'Slow, deep breaths to calm nervous system', 'duration': 300},
        {'name': 'Logical Thinking', 'description': 'Remember this feeling is temporary', 'duration': 60},
    ],
    'neutral': [
        {'name': 'Mindfulness', 'description': 'Be present in the moment', 'duration': 300},
        {'name': 'Quiet Reading', 'description': 'Read a calm, interesting book', 'duration': 600},
        {'name': 'Gentle Yoga', 'description': 'Light stretching and relaxation', 'duration': 300},
        {'name': 'Meditation', 'description': 'Guided or silent meditation', 'duration': 300},
    ],
    'happy': [
        {'name': 'Share Joy', 'description': 'Tell someone about your happiness', 'duration': 60},
        {'name': 'Celebrate', 'description': 'Take a moment to appreciate this feeling', 'duration': 60},
        {'name': 'Capture Memory', 'description': 'Take a photo or journal about this moment', 'duration': 120},
    ]
}

@app.route('/get-coping-strategies', methods=['GET'])
def get_coping_strategies():
    """Get coping strategies for a specific emotion"""
    emotion = request.args.get('emotion', 'neutral').lower()
    
    if emotion in COPING_STRATEGIES_LIBRARY:
        return jsonify({
            'success': True,
            'emotion': emotion,
            'strategies': COPING_STRATEGIES_LIBRARY[emotion]
        })
    return jsonify({'success': False, 'error': 'Emotion not found'})

# ============= GAMIFICATION & ACHIEVEMENTS =============
@app.route('/award-achievement', methods=['POST'])
def award_achievement():
    """Award an achievement/badge to a child"""
    try:
        data = request.json
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        reward_points = {'bronze': 10, 'silver': 25, 'gold': 50, 'platinum': 100}.get(data.get('achievement_type'), 10)
        
        c.execute('''
            INSERT INTO achievements (child_id, achievement_type, reward_points, description)
            VALUES (?, ?, ?, ?)
        ''', (data['child_id'], data['achievement_type'], reward_points, data.get('description', '')))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'reward_points': reward_points, 'message': 'Achievement unlocked! 🎉'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get-achievements', methods=['GET'])
def get_achievements():
    """Get all achievements for a child"""
    try:
        child_id = request.args.get('child_id')
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        c.execute('SELECT achievement_type, earned_date, reward_points, description FROM achievements WHERE child_id=? ORDER BY earned_date DESC', (child_id,))
        achievements = [{'type': row[0], 'date': row[1], 'points': row[2], 'description': row[3]} for row in c.fetchall()]
        
        total_points = sum(a['points'] for a in achievements)
        conn.close()
        
        return jsonify({'success': True, 'achievements': achievements, 'total_points': total_points})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# ============= THERAPIST ALERTS =============
@app.route('/create-alert', methods=['POST'])
def create_alert():
    """Create alert for therapist/parent when child needs intervention"""
    try:
        data = request.json
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        # Determine severity based on emotion
        severity_map = {'sad': 'high', 'angry': 'high', 'fear': 'medium', 'neutral': 'low', 'happy': 'low', 'surprise': 'low'}
        severity = severity_map.get(data.get('emotion', 'neutral'), 'medium')
        
        c.execute('''
            INSERT INTO therapist_alerts (child_id, alert_type, emotion_detected, severity)
            VALUES (?, ?, ?, ?)
        ''', (data['child_id'], data.get('alert_type', 'emotion_change'), data.get('emotion'), severity))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'severity': severity, 'message': f'Alert sent to therapist'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/get-unread-alerts', methods=['GET'])
def get_unread_alerts():
    """Get unread alerts for therapist"""
    try:
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        c.execute('''
            SELECT id, child_id, alert_type, emotion_detected, severity, timestamp 
            FROM therapist_alerts WHERE acknowledged=0 ORDER BY timestamp DESC LIMIT 20
        ''')
        alerts = [{'id': row[0], 'child_id': row[1], 'type': row[2], 'emotion': row[3], 
                  'severity': row[4], 'time': row[5]} for row in c.fetchall()]
        
        conn.close()
        return jsonify({'success': True, 'alerts': alerts, 'count': len(alerts)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# ============= IMPROVED ANALYTICS FOR THERAPY =============
@app.route('/get-therapy-progress', methods=['GET'])
def get_therapy_progress():
    """Get detailed therapy progress report"""
    try:
        child_id = request.args.get('child_id')
        days = int(request.args.get('days', 30))
        
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        
        # Get child info
        c.execute('SELECT name, age, therapy_start_date FROM child_profiles WHERE id=?', (child_id,))
        child_info = c.fetchone()
        
        # Get emotion trends
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        c.execute('''
            SELECT emotion, COUNT(*) as count, AVG(confidence) as avg_confidence
            FROM emotion_records WHERE timestamp > ? GROUP BY emotion
        ''', (start_date,))
        emotion_trends = {row[0]: {'count': row[1], 'avg_confidence': round(row[2], 2)} for row in c.fetchall()}
        
        # Calculate improvement (happy should increase, sad/angry should decrease)
        c.execute('''
            SELECT emotion, COUNT(*) FROM emotion_records 
            WHERE timestamp > ? AND timestamp < ?
            GROUP BY emotion
        ''', (start_date, (datetime.now() - timedelta(days=days//2)).strftime('%Y-%m-%d')))
        early_emotions = dict(c.fetchall())
        
        c.execute('''
            SELECT emotion, COUNT(*) FROM emotion_records 
            WHERE timestamp > ?
            GROUP BY emotion
        ''', ((datetime.now() - timedelta(days=days//2)).strftime('%Y-%m-%d'),))
        recent_emotions = dict(c.fetchall())
        
        improvement_score = calculate_therapy_improvement(early_emotions, recent_emotions)
        
        conn.close()
        
        return jsonify({
            'success': True,
            'child': {'name': child_info[0], 'age': child_info[1], 'start_date': child_info[2]},
            'emotion_trends': emotion_trends,
            'improvement_score': improvement_score,
            'recommendation': generate_therapy_recommendation(emotion_trends, improvement_score)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

def calculate_therapy_improvement(early, recent):
    """Calculate improvement score based on emotion changes"""
    improvement = 0
    
    # More happy is better
    happy_change = (recent.get('happy', 0) - early.get('happy', 0)) / max(early.get('happy', 1), 1)
    improvement += happy_change * 30
    
    # Less sad is better
    sad_change = (early.get('sad', 0) - recent.get('sad', 0)) / max(early.get('sad', 1), 1)
    improvement += sad_change * 30
    
    # Less angry is better
    anger_change = (early.get('anger', 0) - recent.get('anger', 0)) / max(early.get('anger', 1), 1)
    improvement += anger_change * 30
    
    return round(min(improvement, 100), 2)

def generate_therapy_recommendation(emotions, score):
    """Generate personalized therapy recommendations"""
    recommendations = []
    
    total = sum(emotions.values()) if emotions else 1
    happy_pct = (emotions.get('happy', 0) / total) * 100
    sad_pct = (emotions.get('sad', 0) / total) * 100
    anger_pct = (emotions.get('anger', 0) / total) * 100
    
    if score > 50:
        recommendations.append('✅ Excellent progress! Current approach is working well.')
    elif score > 25:
        recommendations.append('📈 Moderate progress. Continue current therapy plan.')
    else:
        recommendations.append('⚠️  Consider adjusting therapy approach.')
    
    if happy_pct > 40:
        recommendations.append('😊 Child showing high happiness! Reinforce positive emotions.')
    
    if sad_pct > 35:
        recommendations.append('😢 High sadness detected. Increase positive interventions.')
    
    if anger_pct > 30:
        recommendations.append('😠 Consider anger management techniques.')
    
    return recommendations

# ============= ERROR HANDLERS =============
@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Route not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

if __name__ == "__main__":
    app.run(debug=True)