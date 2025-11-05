document.addEventListener('DOMContentLoaded', function() {
    const darkModeToggle = document.getElementById('darkModeToggle');
    const html = document.documentElement;
    
    // Ensure light mode is default if no theme is explicitly set
    if (!html.classList.contains('dark')) {
        html.classList.remove('dark');
        html.setAttribute('data-theme', 'light');
    } else {
        html.setAttribute('data-theme', 'dark');
    }
    
    if (darkModeToggle) {
        darkModeToggle.addEventListener('click', function() {
            const isDark = html.classList.contains('dark');
            
            if (isDark) {
                html.classList.remove('dark');
                html.setAttribute('data-theme', 'light');
                sendThemeUpdate('light');
            } else {
                html.classList.add('dark');
                html.setAttribute('data-theme', 'dark');
                sendThemeUpdate('dark');
            }
        });
    }
    
    function sendThemeUpdate(theme) {
        fetch('/darkmode', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ theme: theme })
        })
        .then(response => response.json())
        .then(data => {
            console.log('Theme updated:', data.theme);
        })
        .catch(error => {
            console.error('Error updating theme:', error);
        });
    }
});
