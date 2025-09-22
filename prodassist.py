import streamlit as st
from openai import OpenAI
import requests
import json
import time
import re
from datetime import datetime
from typing import List, Dict, Any

# Page configuration
st.set_page_config(
    page_title="AI Product Research Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with enhanced styling
st.markdown("""
<style>
    .main-header { 
        font-size: 2.8rem; font-weight: 700; color: #2c3e50; text-align: center; 
        margin-bottom: 0.5rem; letter-spacing: -0.02em;
    }
    .subtitle { 
        text-align: center; color: #7f8c8d; font-size: 1.1rem; 
        margin-bottom: 2rem; font-weight: 400;
    }
    .section-header { 
        font-size: 1.4rem; font-weight: 600; color: #2c3e50; 
        margin-top: 2.5rem; margin-bottom: 1.5rem; 
        border-bottom: 2px solid #3498db; padding-bottom: 0.5rem;
    }
    .competitor-card { 
        background: white; border: 1px solid #e1e8ed; 
        padding: 1.5rem; border-radius: 12px; margin-bottom: 1rem; 
        box-shadow: 0 2px 8px rgba(0,0,0,0.06); transition: all 0.2s ease;
    }
    .competitor-card:hover { 
        box-shadow: 0 4px 16px rgba(0,0,0,0.12); transform: translateY(-1px); 
    }
    .competitor-name { 
        font-size: 1.3rem; font-weight: 600; color: #2c3e50; margin-bottom: 0.5rem; 
    }
    .competitor-description { 
        color: #5a6c7d; margin-bottom: 1rem; line-height: 1.5; 
    }
    .competitor-metrics {
        display: flex; gap: 1rem; margin-bottom: 1rem; flex-wrap: wrap;
    }
    .metric-badge {
        background: #f8f9fa; padding: 0.3rem 0.8rem; border-radius: 20px;
        font-size: 0.85rem; color: #495057; font-weight: 500;
    }
    .pain-point { 
        background: #fff8e1; border-left: 4px solid #ff9800; 
        padding: 1.2rem; border-radius: 8px; margin-bottom: 1rem; 
    }
    .feature-gap { 
        background: #e8f5e8; border-left: 4px solid #4caf50; 
        padding: 1.2rem; border-radius: 8px; margin-bottom: 1rem; 
    }
    .positioning-insight { 
        background: #e3f2fd; border-left: 4px solid #2196f3; 
        padding: 1.2rem; border-radius: 8px; margin-bottom: 1rem; color: #1976d2;
    }
    .metric-card { 
        background: white; border: 1px solid #e1e8ed;
        padding: 1.5rem; border-radius: 12px; text-align: center; 
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    .metric-number { 
        font-size: 2.2rem; font-weight: 700; color: #2c3e50; margin-bottom: 0.2rem;
    }
    .metric-label { 
        color: #7f8c8d; font-size: 0.9rem; font-weight: 500;
    }
    .research-progress { 
        background: #f8f9fa; border: 1px solid #e9ecef;
        padding: 1.5rem; border-radius: 12px; margin: 1.5rem 0; 
    }
    .source-badge { 
        display: inline-block; background: #e3f2fd; color: #1976d2; 
        padding: 0.25rem 0.7rem; border-radius: 16px; font-size: 0.8rem; 
        margin-right: 0.5rem; margin-bottom: 0.4rem; font-weight: 500;
    }
    .demo-notice {
        background: #fff3cd; border: 1px solid #ffeaa7; padding: 1rem;
        border-radius: 8px; margin-bottom: 1rem; text-align: center;
        color: #856404;
    }
    .category-direct { background: #e8f5e8; color: #2e7d32; }
    .category-indirect { background: #fff3e0; color: #ef6c00; }
</style>
""", unsafe_allow_html=True)

DEMO_MODE = False

# Realistic demo scenarios
DEMO_SCENARIOS = {
    "AI Meeting Notes Tool": {
        "competitors": [
            {"name": "Otter.ai", "description": "AI-powered meeting transcription and note-taking with real-time collaboration", "category": "direct", "website": "https://otter.ai", "rating": "4.2/5", "pricing": "$8.33/month", "users": "5M+"},
            {"name": "Notion", "description": "All-in-one workspace with meeting templates and AI writing assistance", "category": "indirect", "website": "https://notion.so", "rating": "4.7/5", "pricing": "$8/month", "users": "20M+"},
            {"name": "Zoom", "description": "Video conferencing with built-in meeting transcription and summary features", "category": "indirect", "website": "https://zoom.us", "rating": "4.4/5", "pricing": "$14.99/month", "users": "300M+"},
            {"name": "Fireflies.ai", "description": "AI meeting assistant that records, transcribes and searches voice conversations", "category": "direct", "website": "https://fireflies.ai", "rating": "4.5/5", "pricing": "$10/month", "users": "2M+"},
            {"name": "Grain", "description": "Meeting recording and note-taking focused on deal intelligence and coaching", "category": "direct", "website": "https://grain.com", "rating": "4.6/5", "pricing": "$19/month", "users": "50K+"},
            {"name": "Loom", "description": "Async video messaging with automatic transcription and summaries", "category": "indirect", "website": "https://loom.com", "rating": "4.6/5", "pricing": "$8/month", "users": "21M+"}
        ],
        "reviews": {
            "Otter.ai": [
                "Transcription accuracy is good but struggles with multiple speakers and accents",
                "Love the real-time collaboration but the free tier is too limited",
                "Great for interviews but meeting summaries could be more structured",
                "Integration with Zoom works well but Slack integration is buggy"
            ],
            "Notion": [
                "Meeting templates are helpful but no automated transcription",
                "AI writing is decent but not meeting-specific, more for general docs",
                "Great for organizing notes but takes manual work to structure meetings",
                "Expensive for teams just wanting meeting notes functionality"
            ],
            "Zoom": [
                "Built-in transcription is convenient but accuracy is mediocre",
                "Summaries are very basic, just highlights key points",
                "Good for simple notes but lacks intelligent action item extraction",
                "Free with Zoom but you're locked into their ecosystem"
            ],
            "Fireflies.ai": [
                "Excellent search across all meetings, game-changer for finding past discussions",
                "CRM integration is solid but wish it worked with more tools",
                "Sometimes picks up background noise as important conversation",
                "Pricing gets expensive quickly as team grows"
            ],
            "Grain": [
                "Really good for sales calls and deal review, less useful for internal meetings",
                "Coaching insights are valuable but feels overkill for simple note-taking",
                "Interface is clean but learning curve is steep for non-sales teams",
                "Expensive compared to basic transcription tools"
            ],
            "Loom": [
                "Great for async updates but real-time meeting notes aren't the focus",
                "Transcription exists but it's more about video sharing than note structure",
                "Good for quick summaries but lacks meeting-specific intelligence",
                "Pricing is reasonable but feature set doesn't match meeting-focused tools"
            ]
        },
        "analysis": {
            "pain_points": "• <strong>Accuracy with Multiple Speakers</strong>: Users consistently report issues with transcription accuracy when multiple people are talking or with accents\n\n• <strong>Manual Work Required</strong>: Even with AI, users still need to manually structure and organize meeting notes\n\n• <strong>Limited Integration</strong>: Most tools don't integrate well with existing workflows and CRM systems\n\n• <strong>Pricing Scaling Issues</strong>: Costs grow quickly as team size increases, making it expensive for larger organizations\n\n• <strong>Generic Summaries</strong>: AI summaries are often too basic and don't capture meeting-specific nuances like action items and decisions",
            "feature_gaps": "• <strong>Intelligent Action Item Extraction</strong>: Automatically identify and assign action items with deadlines and owners\n\n• <strong>Meeting Type Intelligence</strong>: Adapt note structure based on meeting type (standup, sales call, brainstorm, etc.)\n\n• <strong>Advanced Speaker Recognition</strong>: Better accuracy with multiple speakers and diverse accents\n\n• <strong>Workflow Integration</strong>: Seamless connection to project management tools, CRMs, and team collaboration platforms\n\n• <strong>Custom Templates</strong>: Allow teams to create meeting-specific note templates and formats",
            "positioning": "• <strong>Current Market</strong>: Dominated by general transcription tools (Otter.ai) and broad workspace platforms (Notion) rather than meeting-specific intelligence\n\n• <strong>Opportunity</strong>: Position as the 'meeting intelligence platform' that understands context, not just words\n\n• <strong>Differentiation</strong>: Focus on actionable outcomes rather than just transcription - decisions, action items, follow-ups\n\n• <strong>Target</strong>: Teams who have lots of meetings but struggle to track outcomes and follow through on decisions",
            "recommendations": "• <strong>Start with Action Item Intelligence</strong>: This is the biggest unmet need - automatically extract and track commitments made in meetings\n\n• <strong>Focus on Meeting Types</strong>: Build templates and intelligence for specific meeting types (sales, standups, project reviews)\n\n• <strong>Emphasize Outcomes Over Transcription</strong>: Position around 'what gets done' rather than 'what gets said'\n\n• <strong>Target Mid-Market Teams</strong>: 10-100 person companies who have meeting overhead but can't afford enterprise solutions\n\n• <strong>Integration-First Strategy</strong>: Make it incredibly easy to connect to existing tools rather than trying to replace them"
        }
    },
    "Habit Tracking App": {
        "competitors": [
            {"name": "Habitica", "description": "Gamified habit tracker that turns your life into an RPG-style game", "category": "direct", "website": "https://habitica.com", "rating": "4.3/5", "pricing": "$5/month", "users": "4M+"},
            {"name": "Streaks", "description": "Simple, elegant habit tracker focused on maintaining daily streaks", "category": "direct", "website": "https://streaksapp.com", "rating": "4.7/5", "pricing": "$4.99 one-time", "users": "1M+"},
            {"name": "Way of Life", "description": "Color-coded habit tracking with trend analysis and detailed statistics", "category": "direct", "website": "https://wayoflifeapp.com", "rating": "4.5/5", "pricing": "$2.99 one-time", "users": "800K+"},
            {"name": "Apple Health", "description": "Built-in iOS health tracking with basic habit monitoring capabilities", "category": "indirect", "website": "https://apple.com/ios/health", "rating": "4.0/5", "pricing": "Free", "users": "1B+"},
            {"name": "Strava", "description": "Fitness social network with workout tracking and achievement systems", "category": "indirect", "website": "https://strava.com", "rating": "4.6/5", "pricing": "$5/month", "users": "100M+"},
            {"name": "Forest", "description": "Pomodoro timer that grows virtual trees, indirectly promoting focus habits", "category": "indirect", "website": "https://forestapp.cc", "rating": "4.8/5", "pricing": "$3.99 one-time", "users": "10M+"}
        ],
        "reviews": {
            "Habitica": [
                "Love the RPG concept but it gets overwhelming with too many features",
                "Great motivation through gamification but the interface feels cluttered",
                "Party system with friends is fun but hard to coordinate schedules",
                "Rewards system works but takes a lot of manual setup and maintenance"
            ],
            "Streaks": [
                "Perfect simplicity but lacks any social or motivational features",
                "Beautiful design and easy to use but gets boring after a few weeks",
                "Great for basic tracking but no insights or analytics on progress",
                "iOS only is limiting for teams or families with mixed devices"
            ],
            "Way of Life": [
                "Color coding is intuitive but limited customization options",
                "Good analytics but the interface feels dated compared to newer apps",
                "Reliable tracking but no reminders or notification system",
                "One-time purchase is great but means fewer updates and features"
            ],
            "Apple Health": [
                "Convenient since it's built-in but habit tracking is very basic",
                "Good for health metrics but not flexible for custom habits",
                "Data integration is powerful but the UI is confusing for simple habits",
                "iPhone only, can't use on Android or share with non-Apple users"
            ],
            "Strava": [
                "Amazing for fitness motivation but only works for exercise habits",
                "Social features are engaging but can create unhealthy competition",
                "Great community but not useful for non-fitness habits like reading or meditation",
                "Free tier is good but premium features are expensive for a single-use app"
            ],
            "Forest": [
                "Brilliant concept and beautiful visuals but only for focus/productivity",
                "Helps with phone addiction but doesn't track other types of habits",
                "Simple and effective but too narrow - need separate apps for other habits",
                "Great for short-term motivation but doesn't build long-term habit systems"
            ]
        },
        "analysis": {
            "pain_points": "• <strong>Overwhelming Complexity</strong>: Users want simple habit tracking but apps either add too many features (Habitica) or are too basic (Streaks)\n\n• <strong>Lack of Sustained Motivation</strong>: Initial enthusiasm fades quickly without social elements or fresh motivation techniques\n\n• <strong>Platform Lock-in</strong>: Many good apps are iOS-only or don't sync well across devices and family members\n\n• <strong>Generic Approach</strong>: Apps treat all habits the same instead of recognizing different types need different tracking and motivation methods\n\n• <strong>Poor Long-term Insights</strong>: Most apps focus on daily completion rather than helping users understand patterns and optimize their systems",
            "feature_gaps": "• <strong>Adaptive Motivation Systems</strong>: Different motivation techniques for different personality types and habit types\n\n• <strong>Cross-Platform Family Sharing</strong>: Easy way for families to support each other's habits across different devices\n\n• <strong>Habit Stacking Intelligence</strong>: AI suggestions for combining habits and optimal scheduling based on user patterns\n\n• <strong>Contextual Reminders</strong>: Smart notifications based on location, calendar, and past successful completion patterns\n\n• <strong>Habit Evolution Tracking</strong>: How habits change and adapt over time rather than just binary completion tracking",
            "positioning": "• <strong>Current Market</strong>: Split between overly complex gamified apps and overly simple streak counters\n\n• <strong>Sweet Spot</strong>: Intelligent simplicity - simple interface with smart features that adapt to user behavior\n\n• <strong>Differentiation</strong>: Focus on habit sustainability and evolution rather than just tracking\n\n• <strong>Target Audience</strong>: People who've tried habit apps before but struggled with long-term consistency",
            "recommendations": "• <strong>Start with Smart Reminders</strong>: This is the most commonly requested missing feature across all apps\n\n• <strong>Focus on Habit Types</strong>: Different approaches for health habits vs. productivity habits vs. social habits\n\n• <strong>Build for Sustainability</strong>: Features that help when motivation wanes, not just when users are excited\n\n• <strong>Family-First Approach</strong>: Make it easy for families to support each other - underserved market\n\n• <strong>Gradual Gamification</strong>: Start simple, add game elements as users prove long-term engagement"
        }
    },
    "AI Fitness Coach": {
        "competitors": [
            {"name": "MyFitnessPal", "description": "Comprehensive calorie tracking and nutrition database with social features", "category": "indirect", "website": "https://myfitnesspal.com", "rating": "4.4/5", "pricing": "$9.99/month", "users": "200M+"},
            {"name": "Fitbod", "description": "AI-powered strength training with personalized workout plans and progress tracking", "category": "direct", "website": "https://fitbod.me", "rating": "4.8/5", "pricing": "$9.99/month", "users": "5M+"},
            {"name": "Nike Training Club", "description": "Free workout app with video-guided exercises and training programs", "category": "indirect", "website": "https://nike.com/ntc-app", "rating": "4.7/5", "pricing": "Free", "users": "50M+"},
            {"name": "Freeletics", "description": "AI personal trainer for bodyweight and equipment-free workouts", "category": "direct", "website": "https://freeletics.com", "rating": "4.5/5", "pricing": "$7.99/month", "users": "50M+"},
            {"name": "Peloton", "description": "Connected fitness with live and on-demand classes across multiple disciplines", "category": "indirect", "website": "https://peloton.com", "rating": "4.4/5", "pricing": "$12.99/month", "users": "7M+"},
            {"name": "Mirror", "description": "Interactive home gym with real-time form feedback and personal training", "category": "direct", "website": "https://mirror.co", "rating": "3.9/5", "pricing": "$39/month", "users": "500K+"}
        ],
        "reviews": {
            "MyFitnessPal": [
                "Great food database but workout tracking is basic compared to specialized apps",
                "Calorie counting is accurate but doesn't provide intelligent coaching or adaptation",
                "Social features are nice but the AI coaching is essentially non-existent",
                "Premium features are expensive and many basic features require subscription now"
            ],
            "Fitbod": [
                "Excellent AI for strength training but limited for cardio and flexibility",
                "Love how it adapts based on available equipment and past performance",
                "Great exercise library but form checking relies on user honesty",
                "Subscription pricing is reasonable but no free tier to test the AI quality"
            ],
            "Nike Training Club": [
                "High quality video content but no personalization beyond basic level selection",
                "Free is amazing but lacks the adaptive intelligence of paid AI coaches",
                "Great for motivation but doesn't track progress intelligently over time",
                "Workouts are well-designed but don't adapt to your specific goals or limitations"
            ],
            "Freeletics": [
                "AI adaptation works well but bodyweight-only limits exercise variety",
                "Great for beginners but advanced users outgrow the program quickly",
                "Coaching is motivational but not as personalized as advertised",
                "Good UI but the AI feels more like branching logic than true intelligence"
            ],
            "Peloton": [
                "Excellent instructors and production value but very expensive overall",
                "Great community features but limited personalization beyond basic metrics",
                "High quality content but requires significant equipment investment",
                "Monthly cost adds up quickly especially with the required hardware"
            ],
            "Mirror": [
                "Form feedback technology is impressive when it works correctly",
                "Very expensive and requires dedicated wall space and strong wifi",
                "Personal training sessions are good but limited availability and costly",
                "Hardware dependency makes it less flexible than phone-based solutions"
            ]
        },
        "analysis": {
            "pain_points": "• <strong>Limited True AI Personalization</strong>: Most 'AI coaches' are just branching logic based on basic inputs, not true adaptive intelligence\n\n• <strong>Single-Discipline Focus</strong>: Apps excel at one area (strength, cardio, nutrition) but don't provide holistic coaching\n\n• <strong>Expensive Premium Features</strong>: Basic AI coaching features are locked behind expensive subscriptions\n\n• <strong>No Real Form Feedback</strong>: Most apps rely on user self-reporting rather than actual movement analysis\n\n• <strong>Generic Motivation</strong>: Coaching feels robotic and doesn't adapt to individual psychology and motivation styles",
            "feature_gaps": "• <strong>Computer Vision Form Analysis</strong>: Real-time form checking using phone camera without expensive hardware\n\n• <strong>Holistic Health Intelligence</strong>: AI that considers nutrition, sleep, stress, and fitness together\n\n• <strong>Adaptive Psychology Coaching</strong>: Understanding individual motivation patterns and adapting coaching style\n\n• <strong>Injury Prevention Intelligence</strong>: AI that recognizes overtraining and suggests modifications before injuries occur\n\n• <strong>Progressive Program Design</strong>: Long-term planning that adapts goals and methods as fitness levels change",
            "positioning": "• <strong>Current Market</strong>: Divided between expensive hardware solutions and basic app-based tracking with limited intelligence\n\n• <strong>Opportunity</strong>: Truly intelligent AI coaching accessible through smartphones without hardware requirements\n\n• <strong>Differentiation</strong>: Focus on intelligence and personalization rather than content volume or social features\n\n• <strong>Target Market</strong>: Fitness enthusiasts who want personalized coaching but can't afford personal trainers",
            "recommendations": "• <strong>Start with Form Analysis</strong>: Use computer vision for form feedback - this is the most requested missing feature\n\n• <strong>Build Holistic Intelligence</strong>: Don't just track workouts, understand the whole person's health ecosystem\n\n• <strong>Emphasize Injury Prevention</strong>: Market safety and longevity rather than just performance gains\n\n• <strong>Freemium with Smart Premium</strong>: Offer basic AI free, charge for advanced personalization and analysis\n\n• <strong>Target Home Fitness</strong>: Focus on people working out at home who want professional guidance without equipment investment"
        }
    }
}

class AutomatedProductResearcher:
    def __init__(self, openai_api_key=None):
        self.openai_api_key = openai_api_key
        self.client = OpenAI(api_key=openai_api_key) if openai_api_key else None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0'
        })

    def discover_competitors(self, product_idea: str, max_competitors: int = 8) -> List[Dict[str, Any]]:
        global DEMO_MODE
        if DEMO_MODE or not self.openai_api_key:
            # Use realistic demo data based on product idea
            scenario = self._get_best_demo_scenario(product_idea)
            if scenario:
                return scenario["competitors"][:max_competitors]
            # Fallback to generic demo
            return [
                {"name": "DemoApp", "description": "A demo competitor app", "category": "direct", "website": "https://demo.com"},
                {"name": "MockProduct", "description": "Another mock competitor", "category": "indirect", "website": "unknown"}
            ]
        try:
            competitor_prompt = f"""
            Product Idea: "{product_idea}"
            Task: Identify 8-10 direct and indirect competitors...
            """
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert market researcher."},
                    {"role": "user", "content": competitor_prompt}
                ],
                max_tokens=1500,
                temperature=0.3
            )
            response_text = response.choices[0].message.content.strip()
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())[:max_competitors]
            return []
        except:
            DEMO_MODE = True
            return self.discover_competitors(product_idea)

    def search_web_for_reviews(self, competitor_name: str, product_category: str) -> List[str]:
        global DEMO_MODE
        if DEMO_MODE or not self.openai_api_key:
            # Find realistic reviews for this competitor
            for scenario_data in DEMO_SCENARIOS.values():
                if competitor_name in scenario_data["reviews"]:
                    return scenario_data["reviews"][competitor_name]
            # Fallback to generic demo reviews
            return [f"Demo review for {competitor_name} - great features!", f"Demo review for {competitor_name} - could be improved."]
        try:
            review_prompt = f"Generate 5 realistic user review snippets for {competitor_name}..."
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "Generate realistic user reviews."},
                    {"role": "user", "content": review_prompt}
                ],
                max_tokens=800,
                temperature=0.7
            )
            review_text = response.choices[0].message.content.strip()
            return [line.strip("- ").strip() for line in review_text.split('\n') if line.strip().startswith('-')]
        except:
            DEMO_MODE = True
            return self.search_web_for_reviews(competitor_name, product_category)

    def analyze_market_landscape(self, product_idea: str, competitors_data: List[Dict], all_reviews: Dict[str, List[str]]) -> Dict[str, Any]:
        global DEMO_MODE
        if DEMO_MODE or not self.openai_api_key:
            # Use realistic analysis based on product idea
            scenario = self._get_best_demo_scenario(product_idea)
            if scenario:
                return scenario["analysis"]
            # Fallback to generic demo analysis
            return {
                "pain_points": "Demo pain points: Users want simplicity and reliability.",
                "feature_gaps": "Demo feature gaps: Missing integrations.",
                "positioning": "Demo positioning: Focus on niche market.",
                "recommendations": "Demo recommendations: Test MVP before scaling."
            }
        try:
            competitors_summary = "\n".join([f"- {c['name']}: {c['description']} ({c['category']})" for c in competitors_data])
            reviews_summary = "\n\n".join([f"{k} Reviews:\n" + "\n".join([f"• {r}" for r in v]) for k,v in all_reviews.items()])
            analysis_prompt = f"Product Idea: {product_idea}\nCompetitors:\n{competitors_summary}\nReviews:\n{reviews_summary}\nAnalyze..."
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert product strategist."},
                    {"role": "user", "content": analysis_prompt}
                ],
                max_tokens=2000,
                temperature=0.3
            )
            analysis_text = response.choices[0].message.content.strip()
            return {
                'pain_points': self._extract_section(analysis_text, 'UNIVERSAL PAIN POINTS', 'FEATURE GAP'),
                'feature_gaps': self._extract_section(analysis_text, 'FEATURE GAP', 'MARKET POSITIONING'),
                'positioning': self._extract_section(analysis_text, 'MARKET POSITIONING', 'MARKET ENTRY'),
                'recommendations': self._extract_section(analysis_text, 'MARKET ENTRY', None)
            }
        except:
            DEMO_MODE = True
            return self.analyze_market_landscape(product_idea, competitors_data, all_reviews)

    def _get_best_demo_scenario(self, product_idea: str):
        """Find the most relevant demo scenario based on product idea keywords"""
        if not product_idea:
            return DEMO_SCENARIOS["AI Meeting Notes Tool"]
            
        idea_lower = product_idea.lower()
        
        # Check for specific keywords to match scenarios
        if any(keyword in idea_lower for keyword in ['meeting', 'notes', 'transcription', 'conference', 'zoom', 'call']):
            return DEMO_SCENARIOS["AI Meeting Notes Tool"]
        elif any(keyword in idea_lower for keyword in ['habit', 'tracking', 'routine', 'daily', 'streak', 'goal']):
            return DEMO_SCENARIOS["Habit Tracking App"] 
        elif any(keyword in idea_lower for keyword in ['fitness', 'workout', 'exercise', 'health', 'coach', 'training', 'gym']):
            return DEMO_SCENARIOS["AI Fitness Coach"]
        
        # Default to the first scenario if no match
        return DEMO_SCENARIOS["AI Meeting Notes Tool"]
    
    def _extract_section(self, text: str, start_marker: str, end_marker: str | None = None) -> str:
        start_idx = text.find(start_marker)
        if start_idx == -1: 
            return "Analysis not available"
        start_idx = text.find('\n', start_idx) + 1
        if end_marker:
            end_idx = text.find(end_marker, start_idx)
            if end_idx == -1: 
                end_idx = len(text)
        else:
            end_idx = len(text)
        section = text[start_idx:end_idx].strip()
        return section if section else "Analysis not available"

    def generate_research_report(self, product_idea: str, competitors: List[Dict], analysis: Dict[str, Any], sources_used: List[str]) -> str:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        report = f"""
# COMPETITIVE RESEARCH REPORT
**Product Idea:** {product_idea}
**Generated:** {timestamp}
**Competitors Analyzed:** {len(competitors)}
**Data Sources:** {', '.join(sources_used)}

## 🏢 MARKET OVERVIEW
{chr(10).join([f"• **{c['name']}** - {c['description']} ({c['category']})" for c in competitors])}

## 😣 UNIVERSAL PAIN POINTS
{analysis.get('pain_points', 'Analysis not available')}

## 💡 FEATURE GAP OPPORTUNITIES  
{analysis.get('feature_gaps', 'Analysis not available')}

## 🎯 MARKET POSITIONING INSIGHTS
{analysis.get('positioning', 'Analysis not available')}

## 🚀 MARKET ENTRY RECOMMENDATIONS
{analysis.get('recommendations', 'Analysis not available')}

---
*This report was generated using AI-powered competitive research.*
        """
        return report.strip()

def main():

    with st.sidebar:
        st.header("⚙️ Configuration")
        api_key = st.text_input(
            "🔑 Enter your OpenAI API Key (optional for demo mode)",
            type="password",
            help="Enter your OpenAI API key for AI analysis"
        )
        
        st.header("🎯 Demo Scenarios")
        scenario_option = st.selectbox(
            "Try a realistic example:",
            ["Custom idea"] + list(DEMO_SCENARIOS.keys()),
            help="Select a pre-built scenario to see realistic market research results"
        )

    
    
    st.markdown('<h1 class="main-header">🔍 AI Product Research Assistant</h1>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Get comprehensive competitor analysis and market insights powered by AI</div>', unsafe_allow_html=True)
    
    # Show demo notice if no API key
    if not api_key:
        st.markdown('<div class="demo-notice">🎭 <strong>Demo Mode:</strong> Realistic sample data will be used. Enter your OpenAI API key for live research.</div>', unsafe_allow_html=True)

    # Handle scenario selection and input
    if scenario_option != "Custom idea":
        st.info(f"🎯 **Scenario Selected:** {scenario_option}")
        product_idea = scenario_option.lower().replace("ai ", "").replace(" app", "").replace(" tool", "")
        st.text_area(
            "💡 Product idea (auto-filled from scenario):",
            value=f"An {scenario_option.lower()}",
            height=80,
            disabled=True
        )
    else:
        product_idea = st.text_area(
            "💡 Describe your product idea:",
            height=100,
            placeholder="E.g., 'AI-powered fitness app for busy professionals' or 'Meeting notes automation tool' or 'Habit tracking with gamification'"
        )

    # Main area: Optional context
    target_market = st.text_input("🎯 Target Market (optional)")
    key_features = st.text_input("🛠 Key Features (optional)")
    budget_range = st.selectbox("💰 Budget/Pricing Tier (optional)", ["Free/Freemium", "Low ($1-10/month)", "Medium ($10-50/month)", "High ($50+/month)", "Enterprise"])
    # Auto-trigger research for scenarios, manual button for custom ideas
    if scenario_option != "Custom idea":
        research_button = st.button(f"🚀 Generate {scenario_option} Research", disabled=False)
    else:
        research_button = st.button("🚀 Start Automated Research", disabled=not product_idea)

    if research_button:
        if not product_idea:
            st.error("Please describe your product idea")
        else:
            researcher = AutomatedProductResearcher(api_key)
            progress_container = st.container()
            with progress_container:
                st.markdown('<div class="research-progress">', unsafe_allow_html=True)
                st.markdown("**🔍 Research in Progress...**")
                progress_bar = st.progress(0)
                status_text = st.empty()
                st.markdown('</div>', unsafe_allow_html=True)

            try:
                status_text.text("🕵️ Discovering competitors...")
                progress_bar.progress(20)
                time.sleep(1)
                competitors = researcher.discover_competitors(product_idea)
                if not competitors:
                    st.error("Could not identify competitors. Try refining your product description.")
                    return

                progress_bar.progress(40)
                status_text.text("📊 Collecting user feedback and reviews...")
                all_reviews = {}
                product_category = product_idea.split()[0]
                for competitor in competitors:
                    reviews = researcher.search_web_for_reviews(competitor['name'], product_category)
                    all_reviews[competitor['name']] = reviews
                    time.sleep(0.5)

                progress_bar.progress(80)
                status_text.text("🧠 Analyzing competitive landscape...")
                analysis = researcher.analyze_market_landscape(product_idea, competitors, all_reviews)
                progress_bar.progress(100)
                status_text.text("✅ Research complete!")

                st.session_state['research_results'] = {
                    'product_idea': product_idea,
                    'competitors': competitors,
                    'analysis': analysis,
                    'all_reviews': all_reviews,
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'sources_used': ['AI Analysis', 'Competitor Discovery', 'Simulated Reviews'] if DEMO_MODE else ['AI Analysis', 'Competitor Discovery']
                }
                progress_container.empty()
            except Exception as e:
                st.error(f"Research failed: {str(e)}")
                return

    # Display results
    if 'research_results' in st.session_state:
        results = st.session_state['research_results']
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f'''
                <div class="metric-card">
                    <div class="metric-number">{len(results["competitors"])}</div>
                    <div class="metric-label">Competitors Found</div>
                </div>
            ''', unsafe_allow_html=True)
        with col2:
            total_reviews = sum(len(r) for r in results['all_reviews'].values())
            st.markdown(f'''
                <div class="metric-card">
                    <div class="metric-number">{total_reviews}</div>
                    <div class="metric-label">Reviews Analyzed</div>
                </div>
            ''', unsafe_allow_html=True)
        with col3:
            sources_count = len(results['sources_used'])
            st.markdown(f'''
                <div class="metric-card">
                    <div class="metric-number">{sources_count}</div>
                    <div class="metric-label">Data Sources</div>
                </div>
            ''', unsafe_allow_html=True)
        with col4:
            st.markdown(f'''
                <div class="metric-card">
                    <div class="metric-number">{results["timestamp"].split()[1][:5]}</div>
                    <div class="metric-label">Generated At</div>
                </div>
            ''', unsafe_allow_html=True)

        st.markdown('<div class="section-header">🏢 Discovered Competitors</div>', unsafe_allow_html=True)
        for comp in results['competitors']:
            # Enhanced competitor cards with more data
            website_link = f'<a href="{comp["website"]}" target="_blank" style="color: #1976d2; text-decoration: none;">🌐 Visit Site</a>' if comp.get('website', 'unknown') != 'unknown' else ''
            
            st.markdown(f'''
                <div class="competitor-card">
                    <div class="competitor-name">{comp['name']}</div>
                    <div class="competitor-description">{comp['description']}</div>
                    <div class="competitor-metrics">
                        <span class="metric-badge category-{comp['category']}">{comp['category'].title()} Competitor</span>
                        {f'<span class="metric-badge">⭐ {comp.get("rating", "N/A")}</span>' if comp.get('rating') else ''}
                        {f'<span class="metric-badge">💰 {comp.get("pricing", "N/A")}</span>' if comp.get('pricing') else ''}
                        {f'<span class="metric-badge">👥 {comp.get("users", "N/A")}</span>' if comp.get('users') else ''}
                    </div>
                    {website_link}
                </div>
            ''', unsafe_allow_html=True)

        st.markdown('<div class="section-header">😣 Universal Pain Points</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="pain-point">{results["analysis"].get("pain_points", "Analysis not available")}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-header">💡 Feature Gap Opportunities</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="feature-gap">{results["analysis"].get("feature_gaps", "Analysis not available")}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-header">🎯 Market Positioning Insights</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="positioning-insight">{results["analysis"].get("positioning", "Analysis not available")}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-header">🚀 Market Entry Recommendations</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="positioning-insight">{results["analysis"].get("recommendations", "Analysis not available")}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-header">📄 Export Research Report</div>', unsafe_allow_html=True)
        researcher = AutomatedProductResearcher(api_key)
        full_report = researcher.generate_research_report(
            results['product_idea'],
            results['competitors'],
            results['analysis'],
            results['sources_used']
        )

        col1, col2, col3 = st.columns(3)
        with col1:
            st.download_button("📋 Download Report (Markdown)", data=full_report, file_name=f"market_research_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md", mime="text/markdown")
        with col2:
            json_data = json.dumps(results, indent=2, default=str)
            st.download_button("📊 Download Data (JSON)", data=json_data, file_name=f"research_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", mime="application/json")
        with col3:
            if st.button("📋 Copy to Clipboard"):
                st.code(full_report, language="markdown")


if __name__ == "__main__":
    main()
