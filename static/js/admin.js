var ctx = document.getElementById('researchHistogram').getContext('2d');
var researchHistogram = new Chart(ctx, {
    type: 'bar',
    data: {
        labels: researchNames,
        datasets: [{
            label: '# of Researches',
            data: researchValues,
            backgroundColor: 'rgba(54, 162, 235, 0.2)',
            borderColor: 'rgba(54, 162, 235, 1)',
            borderWidth: 1
        }]
    },
    options: {
        scales: {
            y: {
                beginAtZero: true
            }
        }
    }
});
