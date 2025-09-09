import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt

# Set page config
st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .insight-box {
        background-color: #e8f4fd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff7f0e;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Main title
st.markdown('<h1 class="main-header">📊 Student Performance Analytics Dashboard</h1>', unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    try:
        df = pd.read_excel('Student_marksheetdata.xlsx')
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

# Load the data
df = load_data()

if df is not None:
    # Display basic info about the dataset
    st.sidebar.markdown("## 📋 Dataset Overview")
    st.sidebar.write(f"**Total Students:** {len(df)}")
    st.sidebar.write(f"**Total Columns:** {len(df.columns)}")
    
    # Show column names
    st.sidebar.markdown("### Columns:")
    for col in df.columns:
        st.sidebar.write(f"• {col}")
    
    # Create filters in sidebar
    st.sidebar.markdown("## 🔍 Filters")
    
    # Subject filters (assuming Math, Physics, Chemistry columns exist, excluding Percentage)
    subject_columns = [col for col in df.columns if any(subject in col.lower() for subject in ['math', 'physics', 'chemistry', 'chem']) and col != 'Percentage']
    
    if subject_columns:
        # Grade-based filters
        st.sidebar.markdown("### Performance Filters")
        
        # Calculate overall average for filtering (but don't add to dataframe yet)
        overall_avg = df[subject_columns].mean(axis=1)
        
        performance_level = st.sidebar.selectbox(
            "Overall Performance Level",
            ["All Students", "Excellent (90+)", "Good (80-89)", "Average (70-79)", "Below Average (60-69)", "Poor (<60)"],
            key="performance_filter"
        )
        
        if performance_level != "All Students":
            if "Excellent" in performance_level:
                df = df[overall_avg >= 90]
            elif "Good" in performance_level:
                df = df[(overall_avg >= 80) & (overall_avg < 90)]
            elif "Average" in performance_level:
                df = df[(overall_avg >= 70) & (overall_avg < 80)]
            elif "Below Average" in performance_level:
                df = df[(overall_avg >= 60) & (overall_avg < 70)]
            elif "Poor" in performance_level:
                df = df[overall_avg < 60]
        
        # Subject-specific grade filters
        st.sidebar.markdown("### Subject Grade Filters")
        for subject in subject_columns:
            subject_grade = st.sidebar.selectbox(
                f"{subject} Grade",
                ["All Grades", "A+ (95+)", "A (90-94)", "B+ (85-89)", "B (80-84)", "C+ (75-79)", "C (70-74)", "D (60-69)", "F (<60)"],
                key=f"grade_{subject}"
            )
            
            if subject_grade != "All Grades":
                if "A+" in subject_grade:
                    df = df[df[subject] >= 95]
                elif "A " in subject_grade:
                    df = df[(df[subject] >= 90) & (df[subject] < 95)]
                elif "B+" in subject_grade:
                    df = df[(df[subject] >= 85) & (df[subject] < 90)]
                elif "B " in subject_grade:
                    df = df[(df[subject] >= 80) & (df[subject] < 85)]
                elif "C+" in subject_grade:
                    df = df[(df[subject] >= 75) & (df[subject] < 80)]
                elif "C " in subject_grade:
                    df = df[(df[subject] >= 70) & (df[subject] < 75)]
                elif "D " in subject_grade:
                    df = df[(df[subject] >= 60) & (df[subject] < 70)]
                elif "F " in subject_grade:
                    df = df[df[subject] < 60]
        
        # Top/Bottom performers filter
        st.sidebar.markdown("### Special Filters")
        special_filter = st.sidebar.selectbox(
            "Special Categories",
            ["All Students", "Top 10%", "Bottom 10%", "Consistent Performers", "Variable Performers"],
            key="special_filter"
        )
        
        if special_filter == "Top 10%":
            threshold = df['Overall_Average'].quantile(0.9)
            df = df[df['Overall_Average'] >= threshold]
        elif special_filter == "Bottom 10%":
            threshold = df['Overall_Average'].quantile(0.1)
            df = df[df['Overall_Average'] <= threshold]
        elif special_filter == "Consistent Performers":
            # Students with low standard deviation across subjects
            df['Score_Std'] = df[subject_columns].std(axis=1)
            threshold = df['Score_Std'].quantile(0.3)  # Bottom 30% in terms of variability
            df = df[df['Score_Std'] <= threshold]
        elif special_filter == "Variable Performers":
            # Students with high standard deviation across subjects
            df['Score_Std'] = df[subject_columns].std(axis=1)
            threshold = df['Score_Std'].quantile(0.7)  # Top 30% in terms of variability
            df = df[df['Score_Std'] >= threshold]
    
    # Display filtered data info
    st.sidebar.markdown(f"**Filtered Students:** {len(df)}")
    
    # Calculate overall average AFTER all filters are applied
    if subject_columns and len(df) > 0:
        df['Overall_Average'] = df[subject_columns].mean(axis=1)
        # Remove any rows with NaN values
        df = df.dropna(subset=subject_columns + ['Overall_Average'])
    
    # Main dashboard content
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Basic Statistics", "📊 Visualizations", "🔍 Detailed Analysis", "💡 Insights"])
    
    with tab1:
        st.markdown("## 📈 Basic Statistics")
        
        if subject_columns and len(df) > 0:
            # Add custom CSS for better styling
            st.markdown("""
            <style>
            .metric-card {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 1rem;
                border-radius: 10px;
                color: white;
                margin: 0.5rem 0;
            }
            .subject-header {
                background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
                padding: 0.5rem 1rem;
                border-radius: 8px;
                color: white;
                text-align: center;
                margin: 1rem 0 0.5rem 0;
            }
            .grade-excellent { color: #28a745; font-weight: bold; }
            .grade-good { color: #17a2b8; font-weight: bold; }
            .grade-average { color: #ffc107; font-weight: bold; }
            .grade-below { color: #fd7e14; font-weight: bold; }
            .grade-poor { color: #dc3545; font-weight: bold; }
            </style>
            """, unsafe_allow_html=True)
            
            # Overview Section
            st.markdown("### 🎯 Performance Overview")
            overview_cols = st.columns(2)
            
            with overview_cols[0]:
                total_students = len(df)
                st.metric("👥 Total Students", f"{total_students}", help="Number of students in dataset")
            
            with overview_cols[1]:
                if 'Overall_Average' in df.columns:
                    overall_avg = df['Overall_Average'].mean()
                    st.metric("📊 Overall Average", f"{overall_avg:.1f}", help="Average score across all subjects")
            
            
            st.markdown("---")
            
            # Subject-wise Statistics
            st.markdown("### 📚 Subject-wise Performance Analysis")
            
            # Create a more organized layout for subjects
            num_subjects = len(subject_columns)
            if num_subjects <= 3:
                subject_cols = st.columns(num_subjects)
            else:
                subject_cols = st.columns(3)
            
            for i, subject in enumerate(subject_columns):
                col_idx = i % 3 if num_subjects > 3 else i
                with subject_cols[col_idx]:
                    # Subject header with gradient
                    st.markdown(f'<div class="subject-header"><h4>📖 {subject}</h4></div>', unsafe_allow_html=True)
                    
                    # Calculate statistics
                    scores = df[subject].dropna()
                    if len(scores) > 0:
                        # Key metrics in a cleaner format
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.metric("📈 Highest", f"{scores.max():.1f}")
                            st.metric("📊 Mean", f"{scores.mean():.1f}")
                        
                        with col2:
                            st.metric("📉 Lowest", f"{scores.min():.1f}")
                            st.metric("📐 Median", f"{scores.median():.1f}")
                        
                        # Standard deviation
                        st.metric("📏 Std Dev", f"{scores.std():.1f}")
                        
                        # Grade distribution with progress bars
                        st.markdown("**🎯 Grade Distribution:**")
                        
                        total_count = len(scores)
                        excellent = len(scores[scores >= 90])
                        good = len(scores[(scores >= 80) & (scores < 90)])
                        average = len(scores[(scores >= 70) & (scores < 80)])
                        below_avg = len(scores[(scores >= 60) & (scores < 70)])
                        poor = len(scores[scores < 60])
                        
                        # Create progress bars for grade distribution
                        st.markdown(f'<span class="grade-excellent">🌟 Excellent (90-100): {excellent} ({excellent/total_count*100:.1f}%)</span>', unsafe_allow_html=True)
                        st.progress(excellent/total_count)
                        
                        st.markdown(f'<span class="grade-good">👍 Good (80-89): {good} ({good/total_count*100:.1f}%)</span>', unsafe_allow_html=True)
                        st.progress(good/total_count)
                        
                        st.markdown(f'<span class="grade-average">⚖️ Average (70-79): {average} ({average/total_count*100:.1f}%)</span>', unsafe_allow_html=True)
                        st.progress(average/total_count)
                        
                        st.markdown(f'<span class="grade-below">⚠️ Below Avg (60-69): {below_avg} ({below_avg/total_count*100:.1f}%)</span>', unsafe_allow_html=True)
                        st.progress(below_avg/total_count)
                        
                        st.markdown(f'<span class="grade-poor">❌ Poor (<60): {poor} ({poor/total_count*100:.1f}%)</span>', unsafe_allow_html=True)
                        st.progress(poor/total_count)
            
            st.markdown("---")
            
            # Overall Performance Summary
            st.markdown("### 🎓 Overall Performance Summary")
            
            if 'Overall_Average' in df.columns:
                overall_cols = st.columns(2)
                
                with overall_cols[0]:
                    st.markdown("**📊 Overall Statistics**")
                    overall_scores = df['Overall_Average'].dropna()
                    if len(overall_scores) > 0:
                        st.metric("Highest Average", f"{overall_scores.max():.1f}")
                        st.metric("Lowest Average", f"{overall_scores.min():.1f}")
                        st.metric("Mean Average", f"{overall_scores.mean():.1f}")
                        st.metric("Median Average", f"{overall_scores.median():.1f}")
                        st.metric("Std Deviation", f"{overall_scores.std():.1f}")
                
                with overall_cols[1]:
                    st.markdown("**🎯 Overall Grade Distribution**")
                    total_students = len(overall_scores)
                    excellent_total = len(overall_scores[overall_scores >= 90])
                    good_total = len(overall_scores[(overall_scores >= 80) & (overall_scores < 90)])
                    average_total = len(overall_scores[(overall_scores >= 70) & (overall_scores < 80)])
                    below_avg_total = len(overall_scores[(overall_scores >= 60) & (overall_scores < 70)])
                    poor_total = len(overall_scores[overall_scores < 60])
                    
                    st.markdown(f'<span class="grade-excellent">🌟 Excellent: {excellent_total} ({excellent_total/total_students*100:.1f}%)</span>', unsafe_allow_html=True)
                    st.progress(excellent_total/total_students)
                    
                    st.markdown(f'<span class="grade-good">👍 Good: {good_total} ({good_total/total_students*100:.1f}%)</span>', unsafe_allow_html=True)
                    st.progress(good_total/total_students)
                    
                    st.markdown(f'<span class="grade-average">⚖️ Average: {average_total} ({average_total/total_students*100:.1f}%)</span>', unsafe_allow_html=True)
                    st.progress(average_total/total_students)
                    
                    st.markdown(f'<span class="grade-below">⚠️ Below Avg: {below_avg_total} ({below_avg_total/total_students*100:.1f}%)</span>', unsafe_allow_html=True)
                    st.progress(below_avg_total/total_students)
                    
                    st.markdown(f'<span class="grade-poor">❌ Poor: {poor_total} ({poor_total/total_students*100:.1f}%)</span>', unsafe_allow_html=True)
                    st.progress(poor_total/total_students)
                
        else:
            st.warning("⚠️ No data available. Please check your filters or data file.")
    
    with tab2:
        st.markdown("## 📊 Advanced Visualizations")
        
        if subject_columns and len(df) > 0:
            
            # Correlation Analysis
            st.markdown("### 📊 Correlation Analysis")
            
            # Correlation heatmap with explanation below
            st.markdown("#### Subject Correlation Heatmap")
            corr_matrix = df[subject_columns].corr()
            fig_corr = px.imshow(
                corr_matrix,
                text_auto=True,
                aspect="auto",
                color_continuous_scale='RdBu',
                title="Subject Correlation Matrix"
            )
            fig_corr.update_layout(height=400)
            st.plotly_chart(fig_corr, width='stretch')
            
            # Correlation explanation and insights in columns below the heatmap
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**📊 Correlation Explanation:**")
                st.markdown("""
                **Correlation values range from -1 to +1:**
                - **+1.0**: Perfect positive correlation (scores move together)
                - **+0.7 to +0.9**: Strong positive correlation
                - **+0.5 to +0.7**: Moderate positive correlation
                - **+0.3 to +0.5**: Weak positive correlation
                - **0.0**: No correlation
                - **Negative values**: Inverse relationship
                """)
            
            with col2:
                st.markdown("**🔍 Key Insights:**")
                for i, subject1 in enumerate(subject_columns):
                    for j, subject2 in enumerate(subject_columns):
                        if i < j:  # Only show upper triangle
                            corr_value = corr_matrix.loc[subject1, subject2]
                            if corr_value > 0.8:
                                strength = "**Very Strong**"
                                interpretation = "Students who excel in one subject tend to excel in the other"
                            elif corr_value > 0.6:
                                strength = "**Strong**"
                                interpretation = "Good performance in one subject is associated with good performance in the other"
                            elif corr_value > 0.4:
                                strength = "**Moderate**"
                                interpretation = "Some relationship between performance in these subjects"
                            else:
                                strength = "**Weak**"
                                interpretation = "Little relationship between these subjects"
                            
                            st.write(f"• **{subject1} ↔ {subject2}**: {strength} correlation ({corr_value:.3f})")
                            st.write(f"  *{interpretation}*")
            
            # Overall Performance Metrics
            st.markdown("### 📈 Overall Performance Overview")
            
            col_a, col_b, col_c, col_d = st.columns(4)
            
            with col_a:
                overall_mean = df['Overall_Average'].mean()
                st.metric("Overall Average", f"{overall_mean:.1f}")
            
            with col_b:
                overall_std = df['Overall_Average'].std()
                st.metric("Performance Variability", f"{overall_std:.1f}")
            
            with col_c:
                pass_rate = len(df[df['Overall_Average'] >= 70]) / len(df) * 100
                st.metric("Pass Rate (70+)", f"{pass_rate:.1f}%")
            
            with col_d:
                excellent_rate = len(df[df['Overall_Average'] >= 90]) / len(df) * 100
                st.metric("Excellence Rate (90+)", f"{excellent_rate:.1f}%")
            
            # Subject Score Analysis
            st.markdown("### 📊 Subject Score Analysis")
            
            # Create a two-column layout for box plot and metrics
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown("#### 📦 Subject Score Distribution Comparison")
                
                # Prepare data for combined box plot
                box_data = []
                for subject in subject_columns:
                    for score in df[subject].dropna():
                        box_data.append({'Subject': subject, 'Score': score})
                
                box_df = pd.DataFrame(box_data)
                
                # Create combined box plot with different colors for each subject
                subject_colors = {
                    'Math Score': '#1f77b4',      # Blue
                    'Physics Score': '#ff7f0e',   # Orange  
                    'Chemistry Score': '#2ca02c'  # Green
                }
                
                fig_combined_box = px.box(
                    box_df,
                    x='Subject',
                    y='Score',
                    color='Subject',
                    title='Subject Score Distribution Comparison',
                    labels={'Score': 'Score', 'Subject': 'Subject'},
                    color_discrete_map=subject_colors
                )
                
                fig_combined_box.update_layout(
                    height=500,
                    showlegend=True,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white'),
                    legend=dict(
                        font=dict(size=12, color='white'),
                        bgcolor='rgba(0,0,0,0.7)',
                        bordercolor='white',
                        borderwidth=1
                    ),
                    xaxis=dict(
                        title=dict(
                            text='Subject',
                            font=dict(size=14, color='white')
                        ),
                        tickfont=dict(size=12, color='white'),
                        gridcolor='rgba(255,255,255,0.1)'
                    ),
                    yaxis=dict(
                        title=dict(
                            text='Score',
                            font=dict(size=14, color='white')
                        ),
                        tickfont=dict(size=12, color='white'),
                        gridcolor='rgba(255,255,255,0.1)'
                    )
                )
                
                st.plotly_chart(fig_combined_box, width='stretch')
            
            with col2:
                st.markdown("#### 📊 Subject Performance Metrics")
                
                # Create a metrics table
                metrics_data = []
                for subject in subject_columns:
                    mean_score = df[subject].mean()
                    median_score = df[subject].median()
                    std_score = df[subject].std()
                    excellent_count = len(df[df[subject] >= 90])
                    excellent_rate = (excellent_count / len(df)) * 100
                    
                    metrics_data.append({
                        'Subject': subject,
                        'Mean': f"{mean_score:.1f}",
                        'Median': f"{median_score:.1f}",
                        'Std Dev': f"{std_score:.1f}",
                        'Excellence Rate': f"{excellent_rate:.1f}%"
                    })
                
                metrics_df = pd.DataFrame(metrics_data)
                st.dataframe(metrics_df, width='stretch', hide_index=True)
            
            # Overall Science Performance Analysis
            st.markdown("### 🧪 Overall Science Performance Analysis")
            
            # Calculate overall science percentage (average of all science subjects)
            df['Science_Percentage'] = df[subject_columns].mean(axis=1)
            
            # Create a two-column layout for pie chart and metrics
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("#### Science Performance Distribution")
                # Create performance categories for science
                df['Science_Category'] = pd.cut(
                    df['Science_Percentage'], 
                    bins=[0, 60, 70, 80, 90, 100], 
                    labels=['F (<60%)', 'D (60-69%)', 'C (70-79%)', 'B (80-89%)', 'A (90-100%)']
                )
                
                # Count students in each category
                category_counts = df['Science_Category'].value_counts().sort_index()
                
                fig_science_pie = px.pie(
                    values=category_counts.values,
                    names=category_counts.index,
                    title="Science Performance Distribution by Grade"
                )
                fig_science_pie.update_layout(
                    height=400,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white')
                )
                st.plotly_chart(fig_science_pie, width='stretch')
            
            with col2:
                st.markdown("#### 🧪 Science Performance Metrics")
                
                col_a, col_b = st.columns(2)
                
                with col_a:
                    science_mean = df['Science_Percentage'].mean()
                    st.metric("Science Average", f"{science_mean:.1f}%")
                
                with col_b:
                    science_median = df['Science_Percentage'].median()
                    st.metric("Science Median", f"{science_median:.1f}%")
                
                with col_a:
                    science_std = df['Science_Percentage'].std()
                    st.metric("Science Std Dev", f"{science_std:.1f}%")
                
                with col_b:
                    science_excellent = len(df[df['Science_Percentage'] >= 90])
                    science_excellent_rate = (science_excellent / len(df)) * 100
                    st.metric("Science Excellence Rate", f"{science_excellent_rate:.1f}%")
            
            # Science performance insights
            st.markdown("#### 💡 Science Performance Insights")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Performance Distribution:**")
                for category in ['A (90-100%)', 'B (80-89%)', 'C (70-79%)', 'D (60-69%)', 'F (<60%)']:
                    if category in category_counts.index:
                        count = category_counts[category]
                        percentage = (count / len(df)) * 100
                        st.write(f"• **{category}**: {count} students ({percentage:.1f}%)")
            
            with col2:
                st.markdown("**Key Statistics:**")
                science_min = df['Science_Percentage'].min()
                science_max = df['Science_Percentage'].max()
                science_range = science_max - science_min
                
                st.write(f"• **Highest Science Score**: {science_max:.1f}%")
                st.write(f"• **Lowest Science Score**: {science_min:.1f}%")
                st.write(f"• **Score Range**: {science_range:.1f}%")
                st.write(f"• **Pass Rate (70%+)**: {len(df[df['Science_Percentage'] >= 70]) / len(df) * 100:.1f}%")
            
            # Student Performance Quadrant Analysis
            st.markdown("### 📊 Student Performance Quadrant Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Calculate performance metrics for each student (using filtered data)
                df['Performance_Std'] = df[subject_columns].std(axis=1)
                df['Performance_Mean'] = df[subject_columns].mean(axis=1)
                df['Performance_Range'] = df[subject_columns].max(axis=1) - df[subject_columns].min(axis=1)
                
                # Create quadrant categories
                high_performance_threshold = 85
                high_consistency_threshold = 3.0  # Lower std dev = more consistent
                
                df['Quadrant'] = 'Average'
                df.loc[(df['Performance_Mean'] >= high_performance_threshold) & (df['Performance_Std'] <= high_consistency_threshold), 'Quadrant'] = 'Stars'
                df.loc[(df['Performance_Mean'] >= high_performance_threshold) & (df['Performance_Std'] > high_consistency_threshold), 'Quadrant'] = 'Inconsistent High'
                df.loc[(df['Performance_Mean'] < high_performance_threshold) & (df['Performance_Std'] <= high_consistency_threshold), 'Quadrant'] = 'Consistent Average'
                df.loc[(df['Performance_Mean'] < high_performance_threshold) & (df['Performance_Std'] > high_consistency_threshold), 'Quadrant'] = 'Need Support'
                
                # Get top 3 students from each category
                top_students_by_quadrant = {}
                for quadrant in ['Stars', 'Inconsistent High', 'Consistent Average', 'Need Support']:
                    quadrant_students = df[df['Quadrant'] == quadrant].copy()
                    if len(quadrant_students) > 0:
                        # Sort by performance mean (descending) and take top 3
                        top_3 = quadrant_students.nlargest(3, 'Performance_Mean')
                        top_students_by_quadrant[quadrant] = top_3
                    else:
                        top_students_by_quadrant[quadrant] = pd.DataFrame()
                
                # Create a cleaner, more digestible quadrant visualization
                fig_quadrant = go.Figure()
                
                # Premium color scheme - much better colors
                quadrant_colors = {
                    'Stars': '#00D4AA',           # Teal - Premium, success
                    'Inconsistent High': '#FF6B35', # Coral - Attention, energy
                    'Consistent Average': '#4A90E2', # Blue - Trust, stability
                    'Need Support': '#E74C3C',     # Red - Urgent, action needed
                }
                
                # Add quadrant background with premium colors
                fig_quadrant.add_shape(
                    type="rect",
                    x0=df['Performance_Mean'].min()-1, y0=high_consistency_threshold,
                    x1=high_performance_threshold, y1=df['Performance_Std'].max()+0.5,
                    fillcolor="rgba(0,212,170,0.12)", line=dict(color="#00D4AA", width=2),
                )
                
                fig_quadrant.add_shape(
                    type="rect",
                    x0=high_performance_threshold, y0=high_consistency_threshold,
                    x1=df['Performance_Mean'].max()+1, y1=df['Performance_Std'].max()+0.5,
                    fillcolor="rgba(255,107,53,0.12)", line=dict(color="#FF6B35", width=2),
                )
                
                fig_quadrant.add_shape(
                    type="rect",
                    x0=df['Performance_Mean'].min()-1, y0=df['Performance_Std'].min()-0.5,
                    x1=high_performance_threshold, y1=high_consistency_threshold,
                    fillcolor="rgba(74,144,226,0.12)", line=dict(color="#4A90E2", width=2),
                )
                
                fig_quadrant.add_shape(
                    type="rect",
                    x0=high_performance_threshold, y0=df['Performance_Std'].min()-0.5,
                    x1=df['Performance_Mean'].max()+1, y1=high_consistency_threshold,
                    fillcolor="rgba(231,76,60,0.12)", line=dict(color="#E74C3C", width=2),
                )
                
                # Add quadrant lines with better visibility
                fig_quadrant.add_hline(y=high_consistency_threshold, line_dash="dash", line_color="white", line_width=2)
                fig_quadrant.add_vline(x=high_performance_threshold, line_dash="dash", line_color="white", line_width=2)
                
                # Add quadrant labels with better positioning
                fig_quadrant.add_annotation(x=78, y=5.5, text="STARS<br>Top Performers<br>High Consistency", 
                                          showarrow=False, font=dict(size=11, color="white"), 
                                          bgcolor="rgba(0,212,170,0.9)", bordercolor="white", borderwidth=1)
                
                fig_quadrant.add_annotation(x=90, y=5.5, text="INCONSISTENT HIGH<br>High Performance<br>Variable Consistency", 
                                          showarrow=False, font=dict(size=11, color="white"), 
                                          bgcolor="rgba(255,107,53,0.9)", bordercolor="white", borderwidth=1)
                
                fig_quadrant.add_annotation(x=78, y=1, text="CONSISTENT AVERAGE<br>Steady Performers<br>High Consistency", 
                                          showarrow=False, font=dict(size=11, color="white"), 
                                          bgcolor="rgba(74,144,226,0.9)", bordercolor="white", borderwidth=1)
                
                fig_quadrant.add_annotation(x=90, y=1, text="NEED SUPPORT<br>Requires Attention<br>Low Performance", 
                                          showarrow=False, font=dict(size=11, color="white"), 
                                          bgcolor="rgba(231,76,60,0.9)", bordercolor="white", borderwidth=1)
                
                # Add only top 3 students from each category
                for quadrant, top_students in top_students_by_quadrant.items():
                    if len(top_students) > 0:
                        # Add ranking numbers
                        for i, (idx, student) in enumerate(top_students.iterrows(), 1):
                            fig_quadrant.add_trace(go.Scatter(
                                x=[student['Performance_Mean']],
                                y=[student['Performance_Std']],
                                mode='markers+text',
                                name=f"{quadrant} #{i}",
                                marker=dict(
                                    size=25,
                                    color=quadrant_colors[quadrant],
                                    opacity=0.9,
                                    line=dict(width=3, color='white')
                                ),
                                text=[f"#{i}"],
                                textposition="middle center",
                                textfont=dict(size=14, color='white', family="Arial Black"),
                                hovertemplate=f"<b>{quadrant} - Rank #{i}</b><br>" +
                                            f"Student ID: {student['ID']}<br>" +
                                            f"Average Performance: {student['Performance_Mean']:.1f}<br>" +
                                            f"Consistency (Std Dev): {student['Performance_Std']:.1f}<br>" +
                                            "<extra></extra>",
                                showlegend=False
                            ))
                
                fig_quadrant.update_layout(
                    title=dict(
                        text='Student Performance Quadrant Analysis<br><sub>Performance vs Consistency Matrix</sub>',
                        font=dict(size=20, color='white'),
                        x=0.5
                    ),
                    xaxis=dict(
                        title=dict(
                            text='Average Performance Score',
                            font=dict(size=16, color='white')
                        ),
                        tickfont=dict(size=14, color='white'),
                        gridcolor='rgba(255,255,255,0.2)',
                        showgrid=True,
                        range=[df['Performance_Mean'].min()-2, df['Performance_Mean'].max()+2],
                        tickmode='linear',
                        tick0=75,
                        dtick=5
                    ),
                    yaxis=dict(
                        title=dict(
                            text='Performance Consistency (Std Dev)<br><sub>Lower = More Consistent</sub>',
                            font=dict(size=16, color='white')
                        ),
                        tickfont=dict(size=14, color='white'),
                        gridcolor='rgba(255,255,255,0.2)',
                        showgrid=True,
                        range=[df['Performance_Std'].min()-1, df['Performance_Std'].max()+1],
                        tickmode='linear',
                        tick0=1,
                        dtick=1
                    ),
                    height=600,
                    showlegend=False,  # Remove legend since we have quadrant labels
                    plot_bgcolor='rgba(0,0,0,0.2)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white')
                )
                
                st.plotly_chart(fig_quadrant, width='stretch')
                
                
                # Add explanation for the quadrant analysis
                st.markdown("**How to Read This Chart:**")
                st.markdown("""
                **This quadrant matrix categorizes students based on:**
                - **X-axis (Performance)**: Average score across all subjects (≥85 = High Performance)
                - **Y-axis (Consistency)**: Standard deviation of scores (≤3.0 = High Consistency)
                
                **Quadrant Meanings:**
                - **Stars (Top-Left)**: High performers who are consistent across all subjects - your top students
                - **Inconsistent High (Top-Right)**: High performers but inconsistent - strong in some subjects, weak in others
                - **Consistent Average (Bottom-Left)**: Consistent but average performers - reliable but need improvement
                - **Need Support (Bottom-Right)**: Students who need targeted support - both performance and consistency issues
                """)
                
                # Add specific insights based on the data
                st.markdown("**🎯 Actionable Insights:**")
                
                # Find students in different quadrants
                high_consistent = df[(df['Performance_Mean'] >= 85) & (df['Performance_Std'] < 5)]
                high_variable = df[(df['Performance_Mean'] >= 85) & (df['Performance_Std'] > 8)]
                low_consistent = df[(df['Performance_Mean'] < 75) & (df['Performance_Std'] < 5)]
                low_variable = df[(df['Performance_Mean'] < 75) & (df['Performance_Std'] > 8)]
                
                if len(high_consistent) > 0:
                    st.write(f"✅ **{len(high_consistent)} students** are high performers and consistent - consider for advanced programs")
                
                if len(high_variable) > 0:
                    st.write(f"⚠️ **{len(high_variable)} students** are high performers but inconsistent - identify weak subjects for targeted support")
                
                if len(low_consistent) > 0:
                    st.write(f"📚 **{len(low_consistent)} students** are consistent but need overall improvement - consider study skills programs")
                
                if len(low_variable) > 0:
                    st.write(f"🚨 **{len(low_variable)} students** need comprehensive support - consider intensive tutoring")
            
            
            # Enhanced Stacked Bar Chart Section
            st.markdown("### 📊 Advanced Grade Distribution Analysis")
            
            # Create comprehensive grade data with better organization
            grade_data = {}
            total_students = len(df)
            
            for subject in subject_columns:
                scores = df[subject].dropna()
                grade_data[subject] = {
                    'Excellent (90+)': len(scores[scores >= 90]),
                    'Good (80-89)': len(scores[(scores >= 80) & (scores < 90)]),
                    'Average (70-79)': len(scores[(scores >= 70) & (scores < 80)]),
                    'Below Avg (60-69)': len(scores[(scores >= 60) & (scores < 70)]),
                    'Poor (<60)': len(scores[scores < 60])
                }
            
            # Enhanced color scheme with better contrast - ordered from best to worst
            grade_categories = ['Excellent (90+)', 'Good (80-89)', 'Average (70-79)', 'Below Avg (60-69)', 'Poor (<60)']
            colors = ['#00C851', '#FFC107', '#E53935', '#FF7043', '#B71C1C']  # Modern, visually appealing shades
            
            # Display percentage distribution chart
            st.markdown("#### 📈 Percentage Distribution")
            fig_percentage = go.Figure()
            
            # Only add traces for categories that have data - reverse order for proper stacking
            for i, category in enumerate(reversed(grade_categories)):
                percentages = []
                has_data = False
                
                for subject in grade_data.keys():
                    total = sum(grade_data[subject].values())
                    if total > 0:
                        percentage = (grade_data[subject][category] / total) * 100
                        percentages.append(percentage)
                        if percentage > 0:
                            has_data = True
                    else:
                        percentages.append(0)
                
                # Only add trace if this category has data in at least one subject
                if has_data:
                    # Get the correct color index for the reversed order
                    color_index = len(grade_categories) - 1 - i
                    fig_percentage.add_trace(go.Bar(
                        name=category,
                        x=list(grade_data.keys()),
                        y=percentages,
                        marker_color=colors[color_index],
                        text=[f'{p:.1f}%' if p > 0 else '' for p in percentages],
                        textposition='inside',
                        textfont=dict(color='white', size=10, family="Arial Black"),
                        hovertemplate=f'<b>{category}</b><br>' +
                                    'Subject: %{x}<br>' +
                                    'Percentage: %{y:.1f}%<br>' +
                                    '<extra></extra>'
                    ))
            
            fig_percentage.update_layout(
                barmode='stack',
                title=dict(
                    text='Grade Distribution by Subject (%)',
                    font=dict(size=16, color='white'),
                    x=0.5
                ),
                xaxis=dict(
                    title=dict(
                        text='Subjects',
                        font=dict(size=14, color='white')
                    ),
                    tickfont=dict(size=12, color='white'),
                    gridcolor='rgba(255,255,255,0.1)'
                ),
                yaxis=dict(
                    title=dict(
                        text='Percentage of Students',
                        font=dict(size=14, color='white')
                    ),
                    tickfont=dict(size=12, color='white'),
                    gridcolor='rgba(255,255,255,0.1)'
                ),
                height=500,
                showlegend=True,
                legend=dict(
                    orientation="v",
                    yanchor="top",
                    y=1,
                    xanchor="left",
                    x=1.02,
                    font=dict(size=12, color='white'),
                    bgcolor='rgba(0,0,0,0.8)',
                    bordercolor='white',
                    borderwidth=1,
                    title=dict(
                        text="Grade Categories",
                        font=dict(size=12, color='white')
                    )
                ),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white')
            )
            
            st.plotly_chart(fig_percentage, width='stretch')
            
            
            
            # Student Support and Performance Flags
            st.markdown("#### 🚨 Student Support & Performance Flags")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**🔴 Top 3 Students Needing Help**")
                
                # Calculate overall average for each student
                df['Overall_Average'] = df[subject_columns].mean(axis=1)
                
                # Find the 3 students with lowest overall averages (who need the most help)
                lowest_3_students = df.nsmallest(3, 'Overall_Average')
                
                for idx, (_, student) in enumerate(lowest_3_students.iterrows(), 1):
                    student_id = student.get('ID', f"Student {idx}")
                    overall_avg = student['Overall_Average']
                    
                    st.markdown(f"**{idx}. Student ID: {student_id}**")
                    
                    # Find subjects where student scored below 80 (areas needing improvement)
                    weak_subjects = []
                    for subject in subject_columns:
                        if student[subject] < 80:
                            weak_subjects.append(f"{subject}: {student[subject]:.1f}")
                    
                    if weak_subjects:
                        st.write(f"   📚 Needs help in: {', '.join(weak_subjects)}")
                    else:
                        st.write(f"   📊 Overall average: {overall_avg:.1f} (lowest performers)")
            
            with col2:
                st.markdown("**🏆 Top 3 Performers by Subject**")
                
                for subject in subject_columns:
                    st.markdown(f"**{subject}:**")
                    top_performers = df.nlargest(3, subject)
                    
                    for idx, (_, student) in enumerate(top_performers.iterrows(), 1):
                        student_id = student.get('ID', f"Student {idx}")
                        score = student[subject]
                        st.write(f"   {idx}. Student ID {student_id}: {score:.1f}")
    
    with tab3:
        st.markdown("## 🔍 Detailed Analysis")
        
        # Top and bottom performers
        if subject_columns:
            st.markdown("### Top and Bottom Performers")
            
            for subject in subject_columns:
                st.markdown(f"#### {subject}")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Top 5 Performers:**")
                    # Show only ID, Name, and the specific subject score
                    top_performers = df.nlargest(5, subject)[['ID', 'Name', subject]]
                    st.dataframe(top_performers, width='stretch')
                
                with col2:
                    st.markdown("**Bottom 5 Performers:**")
                    # Show only ID, Name, and the specific subject score
                    bottom_performers = df.nsmallest(5, subject)[['ID', 'Name', subject]]
                    st.dataframe(bottom_performers, width='stretch')
        
        # Overall performance analysis
        if len(subject_columns) > 1:
            # Calculate overall average for each student
            df['Overall_Average'] = df[subject_columns].mean(axis=1)
    
    with tab4:
        st.markdown("## 💡 Comprehensive Insights & Analytics")
        
        if subject_columns and len(df) > 0:
            # Performance Overview
            st.markdown("### 📊 Performance Overview")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                total_students = len(df)
                st.metric("Total Students", total_students)
            
            with col2:
                overall_mean = df['Overall_Average'].mean()
                st.metric("Overall Average", f"{overall_mean:.1f}")
            
            with col3:
                excellent_count = len(df[df['Overall_Average'] >= 90])
                st.metric("Excellent Students (90+)", excellent_count)
            
            with col4:
                pass_rate = len(df[df['Overall_Average'] >= 70]) / len(df) * 100
                st.metric("Pass Rate (70+)", f"{pass_rate:.1f}%")
            
            # Subject Performance Analysis
            st.markdown("### 📚 Subject Performance Analysis")
            
            subject_insights = []
            for subject in subject_columns:
                scores = df[subject].dropna()
                if len(scores) > 0:
                    mean_score = scores.mean()
                    std_score = scores.std()
                    excellent_rate = len(scores[scores >= 90]) / len(scores) * 100
                    pass_rate = len(scores[scores >= 70]) / len(scores) * 100
                    
                    # Determine performance level
                    if mean_score >= 85:
                        performance_level = "Excellent"
                        color = "🟢"
                    elif mean_score >= 75:
                        performance_level = "Good"
                        color = "🟡"
                    elif mean_score >= 65:
                        performance_level = "Average"
                        color = "🟠"
                    else:
                        performance_level = "Needs Improvement"
                        color = "🔴"
                    
                    subject_insights.append({
                        'subject': subject,
                        'mean': mean_score,
                        'std': std_score,
                        'excellent_rate': excellent_rate,
                        'pass_rate': pass_rate,
                        'performance_level': performance_level,
                        'color': color
                    })
            
            # Display subject insights in a nice format
            for insight in subject_insights:
                with st.expander(f"{insight['color']} {insight['subject']} - {insight['performance_level']}"):
                    col_a, col_b, col_c, col_d = st.columns(4)
                    
                    with col_a:
                        st.metric("Mean Score", f"{insight['mean']:.1f}")
                    with col_b:
                        st.metric("Standard Deviation", f"{insight['std']:.1f}")
                    with col_c:
                        st.metric("Excellent Rate (90+)", f"{insight['excellent_rate']:.1f}%")
                    with col_d:
                        st.metric("Pass Rate (70+)", f"{insight['pass_rate']:.1f}%")
                    
                    # Add specific insights
                    if insight['std'] > 12:
                        st.warning(f"⚠️ High variability in {insight['subject']} scores - consider differentiated instruction")
                    elif insight['std'] < 6:
                        st.success(f"✅ Consistent performance in {insight['subject']} - good teaching effectiveness")
                    
                    if insight['excellent_rate'] > 40:
                        st.success(f"🎉 High excellence rate in {insight['subject']} - students are thriving")
                    elif insight['excellent_rate'] < 15:
                        st.info(f"📈 Opportunity to increase excellence in {insight['subject']}")
            
            # Correlation Insights
            st.markdown("### 🔗 Subject Correlation Insights")
            
            if len(subject_columns) > 1:
                corr_matrix = df[subject_columns].corr()
                
                # Find strongest correlations
                strongest_corr = 0
                strongest_pair = None
                weakest_corr = 1
                weakest_pair = None
                
                for i, subj1 in enumerate(subject_columns):
                    for j, subj2 in enumerate(subject_columns):
                        if i < j:
                            corr = abs(corr_matrix.loc[subj1, subj2])
                            if corr > strongest_corr:
                                strongest_corr = corr
                                strongest_pair = (subj1, subj2, corr_matrix.loc[subj1, subj2])
                            if corr < weakest_corr:
                                weakest_corr = corr
                                weakest_pair = (subj1, subj2, corr_matrix.loc[subj1, subj2])
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if strongest_pair:
                        st.markdown(f"**🔗 Strongest Correlation:** {strongest_pair[0]} ↔ {strongest_pair[1]}")
                        st.metric("Correlation Value", f"{strongest_pair[2]:.3f}")
                        if strongest_pair[2] > 0.8:
                            st.success("Students who excel in one subject tend to excel in the other")
                        elif strongest_pair[2] > 0.6:
                            st.info("Good performance in one subject is associated with good performance in the other")
                
                with col2:
                    if weakest_pair:
                        st.markdown(f"**🔗 Weakest Correlation:** {weakest_pair[0]} ↔ {weakest_pair[1]}")
                        st.metric("Correlation Value", f"{weakest_pair[2]:.3f}")
                        if weakest_pair[2] < 0.4:
                            st.warning("These subjects may require different skill sets or teaching approaches")
            
            # Student Performance Patterns
            st.markdown("### 👥 Student Performance Patterns")
            
            # Calculate performance categories
            high_performers = len(df[df['Overall_Average'] >= 85])
            average_performers = len(df[(df['Overall_Average'] >= 70) & (df['Overall_Average'] < 85)])
            low_performers = len(df[df['Overall_Average'] < 70])
            
            consistent_students = len(df[df[subject_columns].std(axis=1) < 8])
            variable_students = len(df[df[subject_columns].std(axis=1) > 12])
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Performance Distribution:**")
                st.metric("High Performers (85+)", high_performers)
                st.metric("Average Performers (70-84)", average_performers)
                st.metric("Low Performers (<70)", low_performers)
            
            with col2:
                st.markdown("**Consistency Patterns:**")
                st.metric("Consistent Students", consistent_students)
            
            # Actionable Recommendations
            st.markdown("### 🎯 Actionable Recommendations")
            
            recommendations = []
            
            # Subject-specific recommendations
            for insight in subject_insights:
                if insight['mean'] < 75:
                    recommendations.append(f"**{insight['subject']}**: Implement additional support programs - current average is {insight['mean']:.1f}")
                if insight['excellent_rate'] < 20:
                    recommendations.append(f"**{insight['subject']}**: Focus on advanced students - only {insight['excellent_rate']:.1f}% achieving excellence")
                if insight['std'] > 15:
                    recommendations.append(f"**{insight['subject']}**: High variability detected - consider differentiated instruction strategies")
            
            # Overall recommendations
            if overall_mean < 75:
                recommendations.append("**Overall**: Implement comprehensive academic support program")
            if pass_rate < 80:
                recommendations.append("**Overall**: Focus on improving pass rates - current rate is below 80%")
            if high_performers < total_students * 0.3:
                recommendations.append("**Overall**: Develop advanced programs to increase high performers")
            
            # Display recommendations
            for i, rec in enumerate(recommendations, 1):
                st.markdown(f"**{i}.** {rec}")
            
            # Success Metrics
            st.markdown("### 📈 Success Metrics to Track")
            
            success_metrics = [
                f"Overall average score: {overall_mean:.1f} (target: 80+)",
                f"Pass rate: {pass_rate:.1f}% (target: 90%+)",
                f"Excellence rate: {(excellent_count/total_students*100):.1f}% (target: 30%+)",
                f"Performance consistency: {(consistent_students/total_students*100):.1f}% consistent students"
            ]
            
            for metric in success_metrics:
                st.markdown(f"• {metric}")
        else:
            st.warning("⚠️ No data available for insights. Please check your filters or data file.")
    
    # Download option
    st.sidebar.markdown("## 💾 Download Data")
    if st.sidebar.button("Download Filtered Data"):
        csv = df.to_csv(index=False)
        st.sidebar.download_button(
            label="Download CSV",
            data=csv,
            file_name="filtered_student_data.csv",
            mime="text/csv"
        )

else:
    st.error("Please ensure the 'Student_marksheetdata.xlsx' file is in the same directory as this dashboard.")
    st.info("The dashboard will automatically load and analyze your student data once the Excel file is available.")
