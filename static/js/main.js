document.addEventListener('DOMContentLoaded', function() {
    // Password strength meter - specific for add password page
    const passwordInput = document.getElementById('password');
    const strengthContainer = document.getElementById('password-strength-container');
    
    if (passwordInput && strengthContainer) {
        const meter = document.createElement('div');
        meter.className = 'password-strength-meter mt-2';
        meter.innerHTML = `
            <div class="progress">
                <div class="progress-bar" role="progressbar" style="width: 0%"></div>
            </div>
            <small class="strength-feedback"></small>
        `;
        
        // Insert the meter at the beginning of the strength container
        strengthContainer.insertBefore(meter, strengthContainer.firstChild);
        
        passwordInput.addEventListener('input', function() {
            const result = zxcvbn(this.value);
            const progress = meter.querySelector('.progress-bar');
            const feedback = meter.querySelector('.strength-feedback');
            
            const width = (result.score + 1) * 25;
            progress.style.width = `${width}%`;
            
            const colors = ['bg-danger', 'bg-warning', 'bg-info', 'bg-primary', 'bg-success'];
            progress.className = `progress-bar ${colors[result.score]}`;
            
            feedback.textContent = result.feedback.warning || 
                                 (result.feedback.suggestions.length ? 
                                  result.feedback.suggestions[0] : '');
        });
    }

    // Keep existing code for other password inputs if needed
    document.querySelectorAll('input[type="password"]').forEach(input => {
        if (input.id !== 'password') { // Skip the one we already handled
            const meter = document.createElement('div');
            meter.className = 'password-strength-meter mt-2';
            meter.innerHTML = `
                <div class="progress">
                    <div class="progress-bar" role="progressbar" style="width: 0%"></div>
                </div>
                <small class="strength-feedback"></small>
            `;
            input.parentNode.appendChild(meter);
            
            input.addEventListener('input', function() {
                const result = zxcvbn(this.value);
                const progress = meter.querySelector('.progress-bar');
                const feedback = meter.querySelector('.strength-feedback');
                
                const width = (result.score + 1) * 25;
                progress.style.width = `${width}%`;
                
                const colors = ['bg-danger', 'bg-warning', 'bg-info', 'bg-primary', 'bg-success'];
                progress.className = `progress-bar ${colors[result.score]}`;
                
                feedback.textContent = result.feedback.warning || 
                                     (result.feedback.suggestions.length ? 
                                      result.feedback.suggestions[0] : '');
            });
        }
    });
});