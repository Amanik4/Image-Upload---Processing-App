import os
from flask import Flask, request, render_template, redirect, url_for, flash, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image, ImageFilter
import uuid

# Configuration
UPLOAD_FOLDER = 'uploads'
PROCESSED_FOLDER = 'processed'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['PROCESSED_FOLDER'] = PROCESSED_FOLDER
app.secret_key = 'your-secret-key-here'

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('No file part')
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        flash('No selected file')
        return redirect(request.url)
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add unique identifier to avoid filename conflicts
        name, ext = os.path.splitext(filename)
        unique_filename = f"{name}_{uuid.uuid4().hex}{ext}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
        flash('File successfully uploaded')
        return redirect(url_for('process', filename=unique_filename))
    else:
        flash('Invalid file type. Please upload an image file.')
        return redirect(request.url)

@app.route('/process/<filename>')
def process(filename):
    return render_template('process.html', filename=filename)

@app.route('/resize/<filename>')
def resize_image(filename):
    width = request.args.get('width', default=100, type=int)
    height = request.args.get('height', default=100, type=int)
    
    try:
        img = Image.open(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        resized_img = img.resize((width, height))
        
        # Save processed image
        name, ext = os.path.splitext(filename)
        processed_filename = f"{name}_resized_{width}x{height}{ext}"
        resized_img.save(os.path.join(app.config['PROCESSED_FOLDER'], processed_filename))
        
        return send_from_directory(app.config['PROCESSED_FOLDER'], processed_filename, as_attachment=True)
    except Exception as e:
        flash(f'Error processing image: {str(e)}')
        return redirect(url_for('process', filename=filename))

@app.route('/filter/<filename>')
def filter_image(filename):
    filter_type = request.args.get('type', default='blur')
    
    try:
        img = Image.open(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        if filter_type == 'blur':
            filtered_img = img.filter(ImageFilter.BLUR)
        elif filter_type == 'sharpen':
            filtered_img = img.filter(ImageFilter.SHARPEN)
        elif filter_type == 'edge_enhance':
            filtered_img = img.filter(ImageFilter.EDGE_ENHANCE)
        elif filter_type == 'emboss':
            filtered_img = img.filter(ImageFilter.EMBOSS)
        else:
            filtered_img = img  # No filter applied
        
        # Save processed image
        name, ext = os.path.splitext(filename)
        processed_filename = f"{name}_filtered_{filter_type}{ext}"
        filtered_img.save(os.path.join(app.config['PROCESSED_FOLDER'], processed_filename))
        
        return send_from_directory(app.config['PROCESSED_FOLDER'], processed_filename, as_attachment=True)
    except Exception as e:
        flash(f'Error processing image: {str(e)}')
        return redirect(url_for('process', filename=filename))

@app.route('/convert/<filename>')
def convert_image(filename):
    format = request.args.get('format', default='JPEG').upper()
    
    try:
        img = Image.open(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        # Save processed image in new format
        name, ext = os.path.splitext(filename)
        processed_filename = f"{name}_converted.{format.lower()}"
        
        # Handle transparency for certain formats
        if format == 'JPEG' and img.mode in ('RGBA', 'LA', 'P'):
            # Convert RGBA to RGB for JPEG
            rgb_img = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            rgb_img.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            rgb_img.save(os.path.join(app.config['PROCESSED_FOLDER'], processed_filename), format=format)
        else:
            img.save(os.path.join(app.config['PROCESSED_FOLDER'], processed_filename), format=format)
        
        return send_from_directory(app.config['PROCESSED_FOLDER'], processed_filename, as_attachment=True)
    except Exception as e:
        flash(f'Error processing image: {str(e)}')
        return redirect(url_for('process', filename=filename))

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)