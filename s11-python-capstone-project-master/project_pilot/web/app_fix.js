// Fix for app.js - Replace line 278-286 with this:

if (data.success && data.tasks) {
    currentGoal = {
        goal: data.goal,
        availableTime: data.available_time,
        totalEstimatedTime: data.total_estimated_time,
        personalizedTip: data.personalized_tip,
        tasks: data.tasks,  // ADD THIS LINE
        llm_raw: data.llm_raw || null
    };
    currentTasks = data.tasks;
    console.log('Tasks received:', currentTasks);
    hideLoading();
    switchToResults();
} else {
    throw new Error(data.message || 'Failed to generate plan');
}
