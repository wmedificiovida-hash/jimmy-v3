document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    
    const uploadSection = document.querySelector('.upload-section');
    const statusSection = document.getElementById('status-section');
    const resultSection = document.getElementById('result-section');
    
    const filenameEl = document.getElementById('filename');
    const filesizeEl = document.getElementById('filesize');
    const progressBar = document.getElementById('progress-bar');
    const statusText = document.getElementById('status-text');
    
    const downloadBtn = document.getElementById('download-btn');
    const resetBtn = document.getElementById('reset-btn');

    // Manejo de Drag and Drop
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('dragover'), false);
    });

    dropZone.addEventListener('drop', (e) => {
        let dt = e.dataTransfer;
        let files = dt.files;
        if(files.length) handleFile(files[0]);
    });

    browseBtn.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', function() {
        if(this.files.length) handleFile(this.files[0]);
    });

    function handleFile(file) {
        if (!file.name.endsWith('.zip')) {
            alert('Por favor, sube un archivo .zip');
            return;
        }

        filenameEl.textContent = file.name;
        filesizeEl.textContent = (file.size / (1024 * 1024)).toFixed(2) + ' MB';
        
        uploadSection.classList.add('hidden');
        statusSection.classList.remove('hidden');
        progressBar.classList.add('loading');
        statusText.textContent = "Extrayendo ZIP y leyendo Excels...";

        uploadToServer(file);
    }

    async function uploadToServer(file) {
        const formData = new FormData();
        formData.append('file', file);

        try {
            // Usamos ruta relativa para que funcione tanto en local como en producción
            const response = await fetch('/api/generate', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || 'Error en la generación');
            }

            statusText.textContent = "¡Renderizado con éxito!";
            progressBar.classList.remove('loading');
            progressBar.classList.add('done');

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            
            downloadBtn.href = url;
            downloadBtn.download = "Informe_Final_PIT_" + new Date().getTime() + ".docx";

            setTimeout(() => {
                statusSection.classList.add('hidden');
                resultSection.classList.remove('hidden');
            }, 800);

        } catch (error) {
            alert("Error: " + error.message);
            resetUI();
        }
    }

    resetBtn.addEventListener('click', resetUI);

    function resetUI() {
        resultSection.classList.add('hidden');
        statusSection.classList.add('hidden');
        uploadSection.classList.remove('hidden');
        progressBar.classList.remove('loading', 'done');
        fileInput.value = '';
    }
});
