/* ============================================
   PROJECT PILOT - FRONTEND APPLICATION
   ============================================ */

// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// State Management
let currentUser = null;
let currentGoal = null;
let currentTasks = null;

// ============================================
// PAGE NAVIGATION
// ============================================

function switchToWelcome() {
    hideAllPages();
    document.getElementById('welcomePage').classList.add('active');
    currentUser = null;
    currentGoal = null;
    currentTasks = null;
}

function switchToResume() {
    hideAllPages();
    document.getElementById('resumePage').classList.add('active');
}

function switchToForm() {
    hideAllPages();
    document.getElementById('formPage').classList.add('active');
}

function switchToGoal() {
    hideAllPages();
    document.getElementById('goalPage').classList.add('active');
    displayUserSummary();
}

function switchToRoleInfo() {
    hideAllPages();
    document.getElementById('roleInfoPage').classList.add('active');
}

function switchToResults() {
    hideAllPages();
    document.getElementById('resultsPage').classList.add('active');
    displayResults();
}

function goBackToWelcome() {
    if (confirm('Are you sure? This will clear all your progress.')) {
        switchToWelcome();
    }
}

function hideAllPages() {
    const pages = document.querySelectorAll('.page');
    pages.forEach(page => page.classList.remove('active'));
}

// ============================================
// RESUME TAB SWITCHING
// ============================================

function switchResumeTab(tab) {
    const pdfForm = document.getElementById('resumePdfForm');
    const textForm = document.getElementById('resumeTextForm');
    const buttons = document.querySelectorAll('.resume-tab-btn');
    
    buttons.forEach(btn => {
        btn.style.background = '#f3f4f6';
        btn.style.color = '#6b7280';
    });
    
    if (tab === 'pdf') {
        pdfForm.style.display = 'block';
        textForm.style.display = 'none';
        buttons[0].style.background = '#2563eb';
        buttons[0].style.color = 'white';
    } else {
        pdfForm.style.display = 'none';
        textForm.style.display = 'block';
        buttons[1].style.background = '#2563eb';
        buttons[1].style.color = 'white';
    }
}

// ============================================
// FORM HANDLERS
// ============================================

// Setup PDF drag and drop
document.addEventListener('DOMContentLoaded', function() {
    const dropZone = document.getElementById('dropZone');
    if (dropZone) {
        dropZone.addEventListener('click', () => document.getElementById('resumeFile').click());
        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.style.borderColor = '#2563eb';
            dropZone.style.background = '#e0f2fe';
        });
        dropZone.addEventListener('dragleave', () => {
            dropZone.style.borderColor = '#2563eb';
            dropZone.style.background = '#f0f9ff';
        });
        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.style.borderColor = '#2563eb';
            dropZone.style.background = '#f0f9ff';
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                document.getElementById('resumeFile').files = files;
                updateFileName(files[0].name);
            }
        });
        
        document.getElementById('resumeFile').addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                updateFileName(e.target.files[0].name);
            }
        });
    }
});

function updateFileName(name) {
    const fileNameDiv = document.getElementById('fileName');
    if (fileNameDiv) {
        fileNameDiv.textContent = '✓ ' + name;
        fileNameDiv.style.display = 'block';
    }
}

async function handleResumeFileSubmit(event) {
    event.preventDefault();
    
    const name = document.getElementById('pdfName').value.trim();
    const email = document.getElementById('pdfEmail').value.trim();
    const fileInput = document.getElementById('resumeFile');
    const hoursAvailable = parseInt(document.getElementById('pdfHoursAvailable').value);

    if (!name || !email || !fileInput.files.length || !hoursAvailable) {
        showError('Please fill in all required fields and select a PDF file');
        return;
    }

    const file = fileInput.files[0];
    if (!file.name.toLowerCase().endsWith('.pdf')) {
        showError('Please select a valid PDF file');
        return;
    }

    showLoading();

    try {
        const formData = new FormData();
        formData.append('name', name);
        formData.append('email', email);
        formData.append('file', file);
        formData.append('hours_available', hoursAvailable);

        console.log('Submitting PDF resume for:', { name, email, fileName: file.name });
        
        const response = await fetch(`${API_BASE_URL}/profile/onboard/resume/file`, {
            method: 'POST',
            body: formData
        });

        console.log('Response status:', response.status);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('API Error:', errorText);
            throw new Error(`API Error: ${response.status}`);
        }

        const data = await response.json();
        console.log('API Response:', data);
        
        if (data.success && data.user_profile) {
            currentUser = data.user_profile;
            console.log('User profile set:', currentUser);
            hideLoading();
            switchToGoal();
        } else {
            throw new Error(data.message || 'Failed to onboard user');
        }
    } catch (error) {
        hideLoading();
        console.error('Error:', error);
        showError('Failed to process resume PDF. Error: ' + error.message);
    }
}

async function handleResumeSubmit(event) {
    event.preventDefault();
    
    const name = document.getElementById('textName').value.trim();
    const email = document.getElementById('textEmail').value.trim();
    const resumeText = document.getElementById('resumeText').value.trim();
    const hoursAvailable = parseInt(document.getElementById('textHoursAvailable').value);

    if (!name || !email || !resumeText || !hoursAvailable) {
        showError('Please fill in all required fields');
        return;
    }

    showLoading();

    try {
        const userId = generateUserId();
        console.log('Submitting resume for:', { name, email, userId });
        
        const response = await fetch(`${API_BASE_URL}/profile/onboard/resume`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: userId,
                name: name,
                email: email,
                resume_text: resumeText
            })
        });

        console.log('Response status:', response.status);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('API Error:', errorText);
            throw new Error(`API Error: ${response.status}`);
        }

        const data = await response.json();
        console.log('API Response:', data);
        
        if (data.success && data.user_profile) {
            currentUser = data.user_profile;
            console.log('User profile set:', currentUser);
            hideLoading();
            switchToGoal();
        } else {
            throw new Error(data.message || 'Failed to onboard user');
        }
    } catch (error) {
        hideLoading();
        console.error('Error:', error);
        showError('Failed to process resume. Please check console for details. Error: ' + error.message);
    }
}

async function handleFormSubmit(event) {
    event.preventDefault();
    
    const name = document.getElementById('formName').value.trim();
    const email = document.getElementById('formEmail').value.trim();
    const jobTitle = document.getElementById('jobTitle').value.trim();
    const seniority = document.getElementById('seniority').value;
    const skills = document.getElementById('skills').value.trim();
    const interests = document.getElementById('interests').value.trim();
    const hoursAvailable = parseInt(document.getElementById('hoursForm').value);
    const timezone = document.getElementById('timezone').value.trim() || 'UTC';

    if (!name || !email || !jobTitle || !seniority || !skills || !interests || !hoursAvailable) {
        showError('Please fill in all required fields');
        return;
    }

    showLoading();

    try {
        const userId = generateUserId();
        const skillsArray = skills.split(',').map(s => s.trim()).filter(s => s);
        const interestsArray = interests.split(',').map(i => i.trim()).filter(i => i);

        console.log('Submitting form for:', { name, email, userId, seniority });

        const response = await fetch(`${API_BASE_URL}/profile/onboard/day-role`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: userId,
                name: name,
                email: email,
                job_title: jobTitle,
                seniority_level: seniority,
                main_skills: skillsArray,
                career_goals: interestsArray,
                hours_available: hoursAvailable
            })
        });

        console.log('Response status:', response.status);

        if (!response.ok) {
            const errorText = await response.text();
            console.error('API Error:', errorText);
            throw new Error(`API Error: ${response.status}`);
        }

        const data = await response.json();
        console.log('API Response:', data);
        
        if (data.success && data.user_profile) {
            currentUser = data.user_profile;
            currentUser.timezone = timezone;
            console.log('User profile set:', currentUser);
            hideLoading();
            switchToGoal();
        } else {
            throw new Error(data.message || 'Failed to create profile');
        }
    } catch (error) {
        hideLoading();
        console.error('Error:', error);
        showError('Failed to create profile. Please check console for details. Error: ' + error.message);
    }
}

async function handleGoalSubmit(event) {
    event.preventDefault();
    
    if (!currentUser) {
        showError('Please complete your profile first');
        return;
    }

    const goal = document.getElementById('goal').value.trim();
    const timeAvailable = parseInt(document.getElementById('timeAvailable').value);
    const deadline = document.getElementById('deadline').value;

    if (!goal || !timeAvailable) {
        showError('Please fill in all required fields');
        return;
    }

    // Log what we're sending to the API
    console.log('\n' + '='.repeat(60));
    console.log('SENDING TO AI (GOAL CHUNKING):');
    console.log('='.repeat(60));
    console.log('User ID:', currentUser.user_id);
    console.log('User Name:', currentUser.name);
    console.log('User Seniority:', currentUser.role.seniority_level);
    console.log('User Skills:', currentUser.role.top_skills);
    console.log('User Interests:', currentUser.role.career_interests);
    console.log('Goal:', goal);
    console.log('Available Time:', timeAvailable, 'minutes');
    console.log('Deadline:', deadline || 'None');
    console.log('='.repeat(60) + '\n');

    showLoading();

    try {
        console.log('Submitting goal:', { goal, timeAvailable, userId: currentUser.user_id });

        const response = await fetch(`${API_BASE_URL}/planner/chunk`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                user_id: currentUser.user_id,
                goal: goal,
                available_time_minutes: timeAvailable,
                goal_deadline: deadline || null
            })
        });

        console.log('Response status:', response.status);

        if (!response.ok) {
            const errorText = await response.text();
            console.error('API Error:', errorText);
            throw new Error(`API Error: ${response.status}`);
        }

        const data = await response.json();
        
        // Log what we got back from the API
        console.log('\n' + '='.repeat(60));
        console.log('RECEIVED FROM AI:');
        console.log('='.repeat(60));
        console.log('Success:', data.success);
        console.log('Goal:', data.goal);
        console.log('Available Time:', data.available_time, 'minutes');
        console.log('Total Estimated Time:', data.total_estimated_time, 'minutes');
        console.log('Number of Tasks:', data.tasks.length);
        console.log('Personalized Tip:', data.personalized_tip);
        console.log('\nTasks:');
        data.tasks.forEach((task, idx) => {
            console.log(`\nTask ${idx + 1}:`);
            console.log('  Title:', task.title);
            console.log('  Description:', task.description);
            console.log('  Duration:', task.duration_minutes, 'mins');
            console.log('  Priority:', task.priority);
            console.log('  Difficulty:', task.difficulty_level);
            console.log('  Category:', task.category);
            console.log('  Steps:', task.steps);
        });
        console.log('\n' + '='.repeat(60) + '\n');
        
        if (data.success && data.tasks) {
            currentGoal = {
                goal: data.goal,
                availableTime: data.available_time,
                totalEstimatedTime: data.total_estimated_time,
                personalizedTip: data.personalized_tip,
                tasks: data.tasks,
                llm_raw: data.llm_raw || null
            };
            currentTasks = data.tasks;
            console.log('Tasks received:', currentTasks);
            hideLoading();
            switchToResults();
        } else {
            throw new Error(data.message || 'Failed to generate plan');
        }
    } catch (error) {
        hideLoading();
        console.error('Error:', error);
        showError('Failed to generate task plan. Please check console for details. Error: ' + error.message);
    }
}

let newsScrollerInterval = null;
function startNewsScroller(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    // simple auto-scroll: scroll down slowly then reset
    let dir = 1;
    if (newsScrollerInterval) clearInterval(newsScrollerInterval);
    newsScrollerInterval = setInterval(() => {
        try {
            container.scrollTop += dir * 1;
            // reverse if near edges
            if (container.scrollTop + container.clientHeight >= container.scrollHeight - 2) dir = -1;
            if (container.scrollTop <= 0) dir = 1;
        } catch (e) {
            clearInterval(newsScrollerInterval);
            newsScrollerInterval = null;
        }
    }, 60);
}

function stopNewsScroller() {
    if (newsScrollerInterval) {
        clearInterval(newsScrollerInterval);
        newsScrollerInterval = null;
    }
}

async function handleRoleSearch() {
    const role = document.getElementById('roleQuery').value.trim();
    const resultDiv = document.getElementById('roleResult');
    const scroller = document.getElementById('roleNewsScroller');

    if (!role) {
        showError('Please enter a role to search');
        return;
    }

    resultDiv.innerHTML = '<p>Loading role info…</p>';
    scroller.innerHTML = '';
    stopNewsScroller();

    try {
        const resp = await fetch(`${API_BASE_URL}/notifications/role-info/${encodeURIComponent(role)}`);
        if (!resp.ok) {
            const text = await resp.text();
            throw new Error(text || `Status ${resp.status}`);
        }
        const data = await resp.json();

        displayRoleInfo(data);

        // populate news scroller
        const news = data.related_news || [];
        if (news.length === 0) {
            scroller.innerHTML = '<p style="padding:12px;">No related news found.</p>';
        } else {
            scroller.innerHTML = news.map(n => `
                <div style="padding:10px; border-bottom:1px solid #eee; background:#fff;">
                    <a href="${n.url}" target="_blank" style="font-weight:600; color:#111;">${n.headline}</a>
                    <div style="font-size:0.85rem; color:#666; margin-top:6px">${n.source} — ${n.relevance_summary || ''}</div>
                </div>
            `).join('');

            // start auto-scroll
            startNewsScroller('roleNewsScroller');
        }

    } catch (error) {
        console.error('Role search error:', error);
        resultDiv.innerHTML = '';
        scroller.innerHTML = '';
        showError('Failed to fetch role info. Check console for details.');
    }
}

function displayRoleInfo(data) {
    const resultDiv = document.getElementById('roleResult');
    if (!data || !data.success) {
        resultDiv.innerHTML = '<p>Role info not available.</p>';
        return;
    }

    const starter = (data.starter_topics || []).map(t => `<li>${t}</li>`).join('');
    const full = (data.full_topic_list || []).map(t => `<li>${t}</li>`).join('');

    resultDiv.innerHTML = `
        <div style="background:#f8fafc; padding:12px; border-radius:8px;">
            <h3 style="margin-bottom:6px;">${data.role} — <span style="color:#10b981">${data.demand_level}</span></h3>
            <div style="margin-bottom:8px;">Demand score: <strong>${data.demand_score}</strong> / 100</div>
            <div style="display:flex; gap:18px;">
                <div style="flex:1">
                    <h4 style="margin-bottom:6px;">Starter Topics</h4>
                    <ul>${starter}</ul>
                </div>
                <div style="flex:1">
                    <h4 style="margin-bottom:6px;">Full Topic List</h4>
                    <ul style="max-height:160px; overflow:auto; padding-right:8px">${full}</ul>
                </div>
            </div>
        </div>
    `;
}

// ============================================
// DISPLAY FUNCTIONS
// ============================================

function displayUserSummary() {
    if (!currentUser) return;

    const summaryDiv = document.getElementById('userSummary');
    const role = currentUser.role;

    summaryDiv.innerHTML = `
        <div class="summary-item">
            <span class="summary-label">👤 Name:</span>
            <span class="summary-value">${currentUser.name}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">💼 Job Title:</span>
            <span class="summary-value">${role.job_title}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">📊 Seniority Level:</span>
            <span class="summary-value">${role.seniority_level}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">🛠️ Skills:</span>
            <span class="summary-value">${role.top_skills.join(', ')}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">🎯 Career Goals:</span>
            <span class="summary-value">${role.career_interests.join(', ')}</span>
        </div>
    `;
}

function displayResults() {
    if (!currentGoal) return;

    const tasksList = document.getElementById('tasksList');
    tasksList.innerHTML = '';

    // Display parsed tasks if available
    if (currentGoal.tasks && Array.isArray(currentGoal.tasks) && currentGoal.tasks.length > 0) {
        displayParsedTasks(currentGoal.tasks, tasksList);
    }
    
    // Also display raw LLM narrative plan if available
    if (currentGoal.llm_raw) {
        const narrativeDiv = document.createElement('div');
        narrativeDiv.style.cssText = 'background: white; border-radius: 10px; padding: 25px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); margin-top: 30px; border-top: 4px solid #667eea;';
        narrativeDiv.innerHTML = `
            <h3 style="margin-top: 0; margin-bottom: 20px; color: #1f2937; font-size: 1.3rem;">📅 Your Complete Learning Roadmap</h3>
            <div style="line-height: 1.8; color: #374151; font-size: 0.95rem;">
                ${formatLLMNarrative(currentGoal.llm_raw)}
            </div>
        `;
        tasksList.parentElement.appendChild(narrativeDiv);
    }

    // Load news automatically when results are displayed
    loadNewsForGoal();
}

function displayParsedTasks(tasks, container) {
    let html = `<div style="margin-bottom:30px;">
        <h3 style="font-size:1.3rem; color:#2563eb; margin-bottom:20px;">📋 Parsed Tasks</h3>`;
    
    tasks.forEach((task, idx) => {
        const priorityColor = task.priority === 'high' ? '#dc2626' : task.priority === 'medium' ? '#f59e0b' : '#10b981';
        const diffColor = task.difficulty_level === 'easy' ? '#10b981' : task.difficulty_level === 'hard' ? '#dc2626' : '#f59e0b';
        
        html += `
        <div style="border-left:4px solid ${priorityColor}; background:#f9fafb; padding:16px; margin-bottom:16px; border-radius:6px;">
            <div style="display:flex; justify-content:space-between; align-items:start; margin-bottom:10px;">
                <h4 style="margin:0; color:#1f2937; font-size:1.1rem;">Task ${idx + 1}: ${escapeHtml(task.title)}</h4>
                <span style="background:${priorityColor}; color:white; padding:4px 12px; border-radius:20px; font-size:0.85rem; font-weight:600;">
                    ${task.priority?.toUpperCase() || 'MEDIUM'}
                </span>
            </div>
            
            <p style="color:#4b5563; margin:8px 0; font-size:0.95rem;">
                ${escapeHtml(task.description || '')}
            </p>
            
            <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:12px; margin:12px 0;">
                <div style="background:white; padding:10px; border-radius:6px; border-left:3px solid ${diffColor};">
                    <div style="color:#6b7280; font-size:0.85rem; font-weight:500;">⏱️ Duration</div>
                    <div style="color:#1f2937; font-weight:600; font-size:1rem;">${task.duration_minutes || '?'} mins</div>
                </div>
                <div style="background:white; padding:10px; border-radius:6px; border-left:3px solid ${diffColor};">
                    <div style="color:#6b7280; font-size:0.85rem; font-weight:500;">💪 Difficulty</div>
                    <div style="color:#1f2937; font-weight:600; font-size:1rem;">${escapeHtml(task.difficulty_level || 'Medium')}</div>
                </div>
                <div style="background:white; padding:10px; border-radius:6px; border-left:3px solid ${diffColor};">
                    <div style="color:#6b7280; font-size:0.85rem; font-weight:500;">📂 Category</div>
                    <div style="color:#1f2937; font-weight:600; font-size:1rem;">${escapeHtml(task.category || 'General')}</div>
                </div>
            </div>
            
            <div style="background:white; padding:12px; border-radius:6px; margin:12px 0;">
                <div style="color:#1f2937; font-weight:600; margin-bottom:8px; font-size:0.95rem;">✓ Steps:</div>
                <ul style="margin:0; padding-left:20px;">
        `;
        
        if (Array.isArray(task.steps) && task.steps.length > 0) {
            task.steps.forEach(step => {
                html += `<li style="margin:6px 0; color:#374151; font-size:0.9rem;">${escapeHtml(step)}</li>`;
            });
        }
        
        html += `
                </ul>
            </div>
        </div>
        `;
    });
    
    html += `</div>`;
    container.innerHTML = html;
}

function displayRawLLMBeautifully(llmOutput, container) {
    // Format the raw output with beautiful typography
    let formattedContent = formatMarkdownContent(llmOutput);
    
    container.innerHTML = `
        <div class="llm-raw-output">
            <h3>📝 LLM Output</h3>
            <div class="llm-content">${formattedContent}</div>
        </div>
    `;
}

function formatLLMNarrative(markdown) {
    // Split content by Phase headers
    const phaseRegex = /^Phase\s+(\d+):\s*(.+?)$/gm;
    const phases = [];
    let lastIndex = 0;
    let match;
    
    // Find all phases
    while ((match = phaseRegex.exec(markdown)) !== null) {
        if (lastIndex > 0) {
            phases[phases.length - 1].content = markdown.substring(phases[phases.length - 1].startContent, match.index);
        }
        phases.push({
            number: match[1],
            title: match[2],
            startContent: match.index + match[0].length,
            content: ''
        });
        lastIndex = match.index;
    }
    
    // Get content for last phase
    if (phases.length > 0) {
        phases[phases.length - 1].content = markdown.substring(phases[phases.length - 1].startContent);
    }
    
    // If no phases found, treat entire content as one
    if (phases.length === 0) {
        return formatPlainNarrative(markdown);
    }
    
    // Build HTML with phase boxes
    let html = '<div style="display: grid; gap: 20px; margin-top: 20px;">';
    
    phases.forEach((phase, idx) => {
        const colors = ['#3b82f6', '#8b5cf6', '#ec4899', '#f59e0b', '#10b981'];
        const bgColor = colors[idx % colors.length];
        const lightBg = bgColor + '15';
        
        html += `
        <div style="background: white; border-radius: 12px; padding: 25px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); border-left: 6px solid ${bgColor};">
            <div style="display: flex; align-items: center; margin-bottom: 20px;">
                <div style="background: ${bgColor}; color: white; width: 45px; height: 45px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 1.2rem; margin-right: 15px;">
                    ${phase.number}
                </div>
                <h3 style="color: ${bgColor}; font-size: 1.3rem; margin: 0; font-weight: 700;">Phase ${phase.number}: ${escapeHtml(phase.title)}</h3>
            </div>
            <div style="color: #374151; line-height: 1.8; font-size: 0.95rem;">
                ${formatPhaseContent(phase.content)}
            </div>
        </div>
        `;
    });
    
    html += '</div>';
    return html;
}

function formatPhaseContent(content) {
    let html = escapeHtml(content);
    
    // Convert headers
    html = html.replace(/^### (.*?)$/gm, '<h4 style="color: #1f2937; font-size: 1.05rem; margin: 16px 0 10px 0; font-weight: 600; border-bottom: 2px solid #e5e7eb; padding-bottom: 6px;">$1</h4>');
    html = html.replace(/^## (.*?)$/gm, '<h3 style="color: #2563eb; font-size: 1.15rem; margin: 18px 0 12px 0; font-weight: 600;">$1</h3>');
    
    // Convert bold **text** to <strong>
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong style="color: #1f2937; font-weight: 600;">$1</strong>');
    
    // Convert bullet lists with proper formatting
    const lines = html.split('\n');
    let inList = false;
    let result = [];
    
    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        const isBullet = /^\s*[\*\-]\s/.test(line);
        const isNumbered = /^\s*\d+\.\s/.test(line);
        
        if (isBullet || isNumbered) {
            if (!inList) {
                result.push('<ul style="margin: 10px 0; padding-left: 25px;">');
                inList = true;
            }
            const cleanedLine = line.replace(/^\s*[\*\-\d+.]\s+/, '').trim();
            result.push(`<li style="margin: 6px 0; color: #374151;">${cleanedLine}</li>`);
        } else {
            if (inList && line.trim() !== '') {
                result.push('</ul>');
                inList = false;
            }
            if (line.trim() !== '') {
                result.push(`<p style="margin: 8px 0;">${line}</p>`);
            }
        }
    }
    
    if (inList) {
        result.push('</ul>');
    }
    
    return result.join('');
}

function formatPlainNarrative(markdown) {
    // Fallback for content without phases
    let html = escapeHtml(markdown);
    
    // Convert headers
    html = html.replace(/^### (.*?)$/gm, '<h4 style="color: #1f2937; font-size: 1.1rem; margin: 20px 0 12px 0; font-weight: 600; border-bottom: 2px solid #e5e7eb; padding-bottom: 8px;">$1</h4>');
    html = html.replace(/^## (.*?)$/gm, '<h3 style="color: #2563eb; font-size: 1.2rem; margin: 25px 0 15px 0; font-weight: 600;">$1</h3>');
    html = html.replace(/^# (.*?)$/gm, '<h2 style="color: #1f2937; font-size: 1.4rem; margin: 30px 0 20px 0; font-weight: 700;">$1</h2>');
    
    // Convert bold **text** to <strong>
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong style="color: #1f2937; font-weight: 600;">$1</strong>');
    
    // Convert bullet lists
    html = html.replace(/^\* (.*?)$/gm, '<li style="margin: 8px 0;">$1</li>');
    html = html.replace(/^\- (.*?)$/gm, '<li style="margin: 8px 0;">$1</li>');
    
    // Convert numbered lists
    html = html.replace(/^\d+\. (.*?)$/gm, '<li style="margin: 8px 0;">$1</li>');
    
    // Convert line breaks to actual breaks
    html = html.replace(/\n/g, '<br>');
    
    return html;
}

function formatMarkdownContent(content) {
    let formatted = escapeHtml(content);
    
    // Convert markdown-style headings to HTML
    formatted = formatted.replace(/^# ([^\n]+)$/gm, '<h1>$1</h1>');
    formatted = formatted.replace(/^## ([^\n]+)$/gm, '<h2>$1</h2>');
    formatted = formatted.replace(/^### ([^\n]+)$/gm, '<h3>$1</h3>');
    
    // Convert bold **text** to <strong>
    formatted = formatted.replace(/\*\*([^\*]+)\*\*/g, '<strong>$1</strong>');
    
    // Convert numbered lists
    formatted = formatted.replace(/^\s*(\d+)\.\s+([^\n]+)$/gm, '<li>$2</li>');
    
    // Wrap list items in ol
    formatted = formatted.replace(/(<li>.*?<\/li>)/s, function(match) {
        if (!match.includes('<ol>')) {
            return '<ol>' + match + '</ol>';
        }
        return match;
    });
    
    // Convert unordered lists (- item)
    formatted = formatted.replace(/^\s*-\s+([^\n]+)$/gm, '<li>$1</li>');
    
    // Convert paragraphs (preserve line breaks within content)
    const lines = formatted.split('\n');
    let result = [];
    let inList = false;
    let inPre = false;
    
    for (let line of lines) {
        if (line.includes('<ol>') || line.includes('<li>')) {
            inList = true;
            result.push(line);
        } else if (line.includes('</ol>')) {
            inList = false;
            result.push(line);
        } else if (line.trim() === '') {
            if (result.length > 0) result.push('');
        } else if (line.includes('<h') || line.includes('</h')) {
            result.push(line);
        } else {
            result.push(line);
        }
    }
    
    return result.join('\n');
}

function displayBeautifulTasks(llmOutput, container) {
    // Parse the LLM output to extract task information
    const tasks = parseTasksFromLLM(llmOutput);
    const analysis = extractAnalysis(llmOutput);
    
    let html = '';
    
    // Add analysis section if found
    if (analysis) {
        html += `
            <div class="llm-analysis">
                <h3 style="margin-top:0;color:#1f2937;">📊 Goal Analysis</h3>
                <div class="analysis-row">
                    ${analysis.objective ? `<div class="analysis-item">
                        <div class="analysis-label">Objective</div>
                        <div class="analysis-value">${escapeHtml(analysis.objective)}</div>
                    </div>` : ''}
                    ${analysis.duration ? `<div class="analysis-item">
                        <div class="analysis-label">Total Duration</div>
                        <div class="analysis-value">${escapeHtml(analysis.duration)}</div>
                    </div>` : ''}
                    ${analysis.tasks ? `<div class="analysis-item">
                        <div class="analysis-label">Number of Tasks</div>
                        <div class="analysis-value">${escapeHtml(analysis.tasks)}</div>
                    </div>` : ''}
                    ${analysis.complexity ? `<div class="analysis-item">
                        <div class="analysis-label">Complexity</div>
                        <div class="analysis-value">${escapeHtml(analysis.complexity)}</div>
                    </div>` : ''}
                </div>
            </div>
        `;
    }
    
    // Add task cards
    if (tasks.length > 0) {
        html += '<h3 style="color:#1f2937;margin-top:20px;margin-bottom:12px;">📋 Task Breakdown</h3>';
        html += '<div class="tasks-container">';
        
        tasks.forEach((task, idx) => {
            const priorityClass = (task.priority || 'medium').toLowerCase();
            const priorityBadge = task.priority ? `<span class="task-priority priority-${priorityClass}">${escapeHtml(task.priority)}</span>` : '';
            
            html += `
                <div class="task-card ${priorityClass}">
                    <div class="task-header">
                        <h4 class="task-title">${idx + 1}. ${escapeHtml(task.title)}</h4>
                        ${priorityBadge}
                    </div>
                    ${task.description ? `<p class="task-description">${escapeHtml(task.description)}</p>` : ''}
                    <div class="task-meta">
                        ${task.duration ? `<div class="meta-item"><span class="meta-label">⏱️ Duration:</span> <span class="meta-value">${escapeHtml(task.duration)}</span></div>` : ''}
                        ${task.difficulty ? `<div class="meta-item"><span class="meta-label">📊 Difficulty:</span> <span class="meta-value">${escapeHtml(task.difficulty)}</span></div>` : ''}
                    </div>
                    ${task.steps && task.steps.length > 0 ? `
                        <div class="task-steps">
                            <div class="task-steps-title">Steps to Complete:</div>
                            <ul class="task-steps-list">
                                ${task.steps.map(step => `<li>${escapeHtml(step)}</li>`).join('')}
                            </ul>
                        </div>
                    ` : ''}
                </div>
            `;
        });
        html += '</div>';
    }
    
    container.innerHTML = html;
}

function parseTasksFromLLM(llmOutput) {
    const tasks = [];
    
    // Split by task headers (### Task X: pattern)
    const taskRegex = /###\s*Task\s+(\d+):?\s*([^\n]+)/gi;
    let match;
    const matches = [];
    
    while ((match = taskRegex.exec(llmOutput)) !== null) {
        matches.push({ index: match.index, taskNum: match[1], title: match[2].trim(), fullMatch: match[0] });
    }
    
    // Extract task content between matches
    for (let i = 0; i < matches.length; i++) {
        const currentMatch = matches[i];
        const nextMatch = matches[i + 1];
        const endIndex = nextMatch ? nextMatch.index : llmOutput.length;
        const taskContent = llmOutput.substring(currentMatch.index, endIndex);
        
        const task = {
            number: parseInt(currentMatch.taskNum),
            title: currentMatch.title,
            description: '',
            duration: '',
            difficulty: '',
            priority: '',
            steps: []
        };
        
        // Extract description
        const descMatch = taskContent.match(/\*\*Description:\*\*\s*([^\n]+)/i);
        if (descMatch) task.description = descMatch[1].trim();
        
        // Extract duration
        const durationMatch = taskContent.match(/\*\*Duration:\*\*\s*([^\n]+)/i);
        if (durationMatch) task.duration = durationMatch[1].trim();
        
        // Extract difficulty
        const diffMatch = taskContent.match(/\*\*Difficulty:\*\*\s*([^\n]+)/i);
        if (diffMatch) task.difficulty = diffMatch[1].trim();
        
        // Extract priority
        const prioMatch = taskContent.match(/\*\*Priority:\*\*\s*([^\n]+)/i);
        if (prioMatch) task.priority = prioMatch[1].trim();
        
        // Extract steps
        const stepsMatch = taskContent.match(/\*\*Steps:\*\*([\s\S]*?)(?=###|##|$)/i);
        if (stepsMatch) {
            const stepsText = stepsMatch[1];
            const stepLines = stepsText.split('\n').filter(line => line.trim().match(/^\s*[1-9]\./));
            task.steps = stepLines.map(line => line.replace(/^\s*[1-9]\.\s*/, '').trim()).filter(s => s);
        }
        
        if (task.title) tasks.push(task);
    }
    
    return tasks;
}

function extractAnalysis(llmOutput) {
    const analysis = {};
    
    // Extract from Goal Analysis section
    const objMatch = llmOutput.match(/Objective:\s*([^\n]+)/i);
    if (objMatch) analysis.objective = objMatch[1].trim();
    
    const durationMatch = llmOutput.match(/Total Duration:\s*([^\n]+)/i);
    if (durationMatch) analysis.duration = durationMatch[1].trim();
    
    const tasksMatch = llmOutput.match(/Number of Tasks:\s*([^\n]+)/i);
    if (tasksMatch) analysis.tasks = tasksMatch[1].trim();
    
    const complexMatch = llmOutput.match(/Complexity.*?:\s*([^\n]+)/i);
    if (complexMatch) analysis.complexity = complexMatch[1].trim();
    
    return Object.keys(analysis).length > 0 ? analysis : null;
}

// Simple HTML escape utility
function escapeHtml(unsafe) {
    if (!unsafe && unsafe !== '') return '';
    return unsafe
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

// ============================================
// UTILITY FUNCTIONS
// ============================================

function generateUserId() {
    return `user_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

function showLoading() {
    document.getElementById('loadingOverlay').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loadingOverlay').classList.add('hidden');
}

function showError(message) {
    document.getElementById('errorMessage').textContent = message;
    document.getElementById('errorModal').classList.remove('hidden');
}

function showSuccess(message) {
    alert(message);
}

function closeErrorModal() {
    document.getElementById('errorModal').classList.add('hidden');
}

function downloadPlan() {
    if (!currentUser || !currentGoal || !currentTasks) {
        showError('No plan to download');
        return;
    }
    const planText = buildPlanText();

    // Create download link
    const element = document.createElement('a');
    element.setAttribute('href', 'data:text/plain;charset=utf-8,' + encodeURIComponent(planText));
    element.setAttribute('download', `project-pilot-plan-${Date.now()}.txt`);
    element.style.display = 'none';
    
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
}

function buildPlanText() {
    if (!currentUser || !currentGoal || !currentTasks) return '';

    let planText = `PROJECT PILOT - TASK PLAN
=====================================

USER PROFILE
Name: ${currentUser.name}
Email: ${currentUser.email}
Job Title: ${currentUser.role.job_title}
Seniority Level: ${currentUser.role.seniority_level}
Skills: ${currentUser.role.top_skills.join(', ')}
Career Goals: ${currentUser.role.career_interests.join(', ')}

GOAL
${currentGoal.goal}
Available Time: ${currentGoal.availableTime} minutes
Estimated Total: ${currentGoal.totalEstimatedTime} minutes

PERSONALIZED TIP
${currentGoal.personalizedTip}

TASKS
=====================================
`;

    currentTasks.forEach((task, index) => {
        planText += `
${index + 1}. ${task.title}
   Duration: ${task.duration_minutes} minutes
   Priority: ${task.priority}
   Difficulty: ${task.difficulty_level}
   
   ${task.description}
   
   Steps:
`;
        if (task.steps && task.steps.length > 0) {
            task.steps.forEach(step => {
                planText += `   - ${step}\n`;
            });
        } else {
            planText += `   - Complete this task\n`;
        }
    });

    planText += `
=====================================
Generated by Project Pilot
${new Date().toLocaleString()}
`;

    return planText;
}

// ============================================
// DOWNLOAD & EMAIL FUNCTIONS
// ============================================

function downloadTasksAsJSON() {
    if (!currentUser || !currentGoal || !currentTasks) {
        showError('No plan available to download');
        return;
    }

    const planData = {
        metadata: {
            generatedAt: new Date().toISOString(),
            generatedBy: 'Project Pilot'
        },
        userProfile: {
            name: currentUser.name,
            email: currentUser.email,
            jobTitle: currentUser.role.job_title,
            seniorityLevel: currentUser.role.seniority_level,
            skills: currentUser.role.top_skills,
            careerGoals: currentUser.role.career_interests
        },
        goal: {
            title: currentGoal.goal,
            availableTimeMinutes: currentGoal.availableTime,
            estimatedTotalMinutes: currentGoal.totalEstimatedTime,
            personalizedTip: currentGoal.personalizedTip
        },
        tasks: currentTasks.map((task, idx) => ({
            taskNumber: idx + 1,
            title: task.title,
            description: task.description,
            durationMinutes: task.duration_minutes,
            priority: task.priority,
            difficulty: task.difficulty_level,
            steps: task.steps || ['Complete this task']
        }))
    };

    const dataStr = JSON.stringify(planData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `project-pilot-plan-${Date.now()}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    
    showSuccess('Plan downloaded as JSON');
}

function downloadTasksAsCSV() {
    if (!currentUser || !currentGoal || !currentTasks) {
        showError('No plan available to download');
        return;
    }

    let csv = 'Project Pilot - Task Plan\n';
    csv += `Generated: ${new Date().toLocaleString()}\n`;
    csv += `Goal: ${currentGoal.goal}\n`;
    csv += `User: ${currentUser.name} (${currentUser.email})\n\n`;
    
    csv += 'Task #,Title,Description,Duration (mins),Priority,Difficulty,Steps\n';
    
    currentTasks.forEach((task, idx) => {
        const stepsText = (task.steps || ['Complete this task']).map(s => `"${s}"`).join('; ');
        csv += `"${idx + 1}","${task.title.replace(/"/g, '""')}","${(task.description || '').replace(/"/g, '""')}","${task.duration_minutes}","${task.priority}","${task.difficulty_level}","${stepsText}"\n`;
    });

    const csvBlob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(csvBlob);
    link.setAttribute('href', url);
    link.setAttribute('download', `project-pilot-plan-${Date.now()}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showSuccess('Plan downloaded as CSV');
}

async function emailTasks() {
    if (!currentUser || !currentGoal || !currentTasks) {
        showError('No plan available to email');
        return;
    }

    showLoading();

    try {
        const planData = buildPlanText();
        const response = await fetch(`${API_BASE_URL}/notifications/email-tasks`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                user_id: currentUser.user_id,
                email: currentUser.email,
                goal: currentGoal.goal,
                tasks: currentTasks,
                plan_text: planData
            })
        });

        if (!response.ok) {
            const errorText = await response.text();
            console.error('API Error:', errorText);
            throw new Error(`API Error: ${response.status}`);
        }

        const data = await response.json();
        hideLoading();

        if (data.success) {
            if (data.mode === 'mock') {
                // Mock mode - email not actually sent
                alert('📧 Demo Mode\n\n' + data.message + 
                      '\n\n' + (data.info || '') + 
                      '\n\nYou can still download the plan as JSON or CSV!');
            } else {
                // Real mode - email sent
                alert(`✓ Email sent to ${currentUser.email}`);
            }
        } else {
            showError(data.message || 'Failed to send email');
        }
    } catch (error) {
        hideLoading();
        console.error('Email error:', error);
        showError('Failed to send email. Error: ' + error.message);
    }
}

async function sendPlanEmail() {
    if (!currentUser || !currentGoal || !currentTasks) {
        showError('No plan available to send');
        return;
    }

    const subject = `Your Project Pilot Plan: ${currentGoal.goal}`;
    const body = buildPlanText();

    showLoading();

    try {
        const resp = await fetch(`${API_BASE_URL}/notifications/send-plan`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_id: currentUser.user_id, subject: subject, body: body })
        });

        if (!resp.ok) {
            const text = await resp.text();
            throw new Error(text || `Status ${resp.status}`);
        }

        const data = await resp.json();
        hideLoading();

        if (data.success) {
            alert('Plan emailed to ' + data.user_email);
        } else {
            showError('Failed to send plan.');
        }
    } catch (err) {
        hideLoading();
        console.error('Send plan error:', err);
        showError('Failed to send plan. Check console for details.');
    }
}

// ============================================
// INITIALIZATION
// ============================================

async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`, {
            method: 'GET'
        });
        if (response.ok) {
            console.log('✅ FastAPI backend is running on port 8000');
            return true;
        }
    } catch (error) {
        console.warn('⚠️  FastAPI backend not responding');
        console.warn('API URL:', API_BASE_URL);
        return false;
    }
}

// ============================================
// TAB SWITCHING AND NEWS FUNCTIONALITY
// ============================================

function switchTab(tabName) {
    // Hide all tab contents
    const tabContents = document.querySelectorAll('.tab-content');
    tabContents.forEach(content => content.classList.remove('active'));
    
    // Remove active class from all tab buttons
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => btn.classList.remove('active'));
    
    // Show selected tab
    const selectedTab = document.getElementById(tabName);
    if (selectedTab) {
        selectedTab.classList.add('active');
    }
    
    // Activate corresponding button
    event.target.classList.add('active');
}

async function loadNewsForGoal() {
    const newsList = document.getElementById('newsList');
    
    if (!currentUser || !currentUser.user_id) {
        newsList.innerHTML = '<div class="news-empty">Please complete your profile first.</div>';
        return;
    }

    // Show loading state
    newsList.innerHTML = '<div class="news-loading"><div class="spinner"></div><p>Loading personalized news...</p></div>';

    try {
        console.log('📰 Fetching news for user:', currentUser.user_id);
        
        const response = await fetch(`${API_BASE_URL}/notifications/news/${currentUser.user_id}`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            }
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }

        const data = await response.json();
        
        if (!data.success) {
            newsList.innerHTML = '<div class="news-empty">⚠️ Could not load news. Please try again.</div>';
            return;
        }

        if (!data.news_items || data.news_items.length === 0) {
            newsList.innerHTML = '<div class="news-empty">No news articles found for your interests.</div>';
            return;
        }

        // Display news items
        newsList.innerHTML = '';
        data.news_items.forEach((newsItem, index) => {
            const newsCard = document.createElement('div');
            newsCard.className = 'news-card';
            newsCard.innerHTML = `
                <div class="news-headline">
                    ${index + 1}. ${escapeHtml(newsItem.headline)}
                </div>
                <div class="news-source">${escapeHtml(newsItem.source)}</div>
                
                <div class="news-relevance">
                    <div class="news-relevance-label">💡 Why This Matters To You:</div>
                    ${escapeHtml(newsItem.relevance_summary)}
                </div>
                
                <a href="${newsItem.url}" target="_blank" class="news-link">
                    Read Full Article →
                </a>
            `;
            newsList.appendChild(newsCard);
        });

        console.log('✅ Loaded', data.news_items.length, 'news items');
        console.log('📊 User interests:', data.user_interests);
        
    } catch (error) {
        console.error('❌ Error loading news:', error);
        newsList.innerHTML = `<div class="news-empty">❌ Error loading news: ${error.message}</div>`;
    }
}

document.addEventListener('DOMContentLoaded', async function() {
    console.log('Project Pilot Web Interface loaded');
    console.log('API Base URL:', API_BASE_URL);
    
    // Check if API is available
    const apiAvailable = await checkAPIHealth();
    if (!apiAvailable) {
        console.warn('⚠️  Make sure FastAPI server is running on http://localhost:8000');
    }
    
    switchToWelcome();
});


