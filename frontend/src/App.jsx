import React, { useState } from 'react';
import { Sparkles } from 'lucide-react';

function App() {
  const [resumeText, setResumeText] = useState('');
  const [jdText, setJdText] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleAnalyze = async () => {
    if (!resumeText || !jdText) return;
    
    setLoading(true);
    setResult(null);
    
    try {
      const response = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          resume_text: resumeText,
          jd_text: jdText
        })
      });
      
      if (!response.ok) throw new Error("Network response was not ok");
      
      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error("Error analyzing skills:", error);
      alert("Failed to connect to backend. Make sure it's running.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header>
        <h1>AI-Adaptive Onboarding</h1>
        <p>Personalized learning pathways powered by intelligent skill-gap analysis</p>
      </header>

      {!result && !loading && (
        <div className="upload-section">
          <div className="input-group">
            <div className="input-field">
              <label>Applicant Resume</label>
              <textarea 
                placeholder="Paste the resume content here..."
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
              />
            </div>
            <div className="input-field">
              <label>Target Job Description</label>
              <textarea 
                placeholder="Paste the job requirements here..."
                value={jdText}
                onChange={(e) => setJdText(e.target.value)}
              />
            </div>
          </div>
          
          <button 
            className="btn-primary" 
            onClick={handleAnalyze}
            disabled={!resumeText || !jdText}
          >
            <Sparkles size={20} style={{ display: 'inline', marginRight: '8px', verticalAlign: 'text-bottom' }} />
            Generate Personalized Pathway
          </button>
        </div>
      )}

      {loading && (
        <div className="loading-state">
          Deep reasoning in progress... Identifying skill gaps and mapping to catalog.
        </div>
      )}

      {result && (
        <div className="results-container">
          <div className="skills-summary">
            <div className="skills-col">
              <h3>Missing Skills (Detected Gap)</h3>
              <div className="tags">
                {result.skill_gaps.map((skill, idx) => (
                  <span key={idx} className="tag gap">{skill}</span>
                ))}
                {result.skill_gaps.length === 0 && <span className="tag">No major gaps detected!</span>}
              </div>
            </div>
            <div className="skills-col">
              <h3>Extracted User Skills</h3>
              <div className="tags">
                {result.extracted_user_skills.slice(0, 8).map((skill, idx) => (
                  <span key={idx} className="tag">{skill}</span>
                ))}
                {result.extracted_user_skills.length > 8 && <span className="tag">+{result.extracted_user_skills.length - 8} more</span>}
              </div>
            </div>
          </div>

          <h2>Your Recommended Journey</h2>
          
          <div className="timeline">
            {result.recommendations.map((rec, idx) => (
              <div key={idx} className="timeline-item">
                <div className="timeline-marker"></div>
                <div className="course-id">{rec.course_id}</div>
                <h3 className="course-title">{rec.course_name}</h3>
                <div className="reasoning-box">
                  <span className="reasoning-label">Reasoning Trace</span>
                  {rec.reasoning}
                </div>
              </div>
            ))}
            
            {result.recommendations.length === 0 && (
              <div className="timeline-item">
                <div className="timeline-marker"></div>
                <h3 className="course-title">Ready for Onboarding!</h3>
                <p style={{ color: 'var(--text-muted)' }}>No additional training required for this role.</p>
              </div>
            )}
          </div>
          
          <button 
            className="btn-primary" 
            style={{ marginTop: '30px', background: 'transparent', border: '1px solid var(--primary)', color: 'var(--primary)' }}
            onClick={() => setResult(null)}
          >
            Start New Analysis
          </button>
        </div>
      )}
    </div>
  );
}

export default App;
