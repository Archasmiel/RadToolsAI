import base64
import os
from io import BytesIO

from flask import render_template, redirect, flash, request, Flask
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from pneumothorax import predict_pneumothorax, pneumothorax_model
from src import utility
from src.services import db
from src.db_models import ResearchLog


def setup(app: Flask):

    @app.route('/pneumothorax', methods=['GET', 'POST'])
    @login_required
    def pneumothorax():
        if request.method == 'POST':
            if 'predict' in request.form:
                if 'file' not in request.files:
                    flash('No file part', 'danger')
                    return redirect(request.url)

                file = request.files['file']

                if file.filename == '':
                    flash('No selected file', 'danger')
                    return redirect(request.url)

                if not utility.allowed_file(file.filename) or not utility.validate_mime_type(file):
                    flash('Invalid file format or MIME type. Allowed formats are jpg, jpeg, png, dcm.', 'danger')
                    return redirect(request.url)

                if not utility.validate_image_content(file):
                    flash('Invalid file content.', 'danger')
                    return redirect(request.url)

                user_folder = utility.create_user_folder(current_user.unique_id)
                pneumothorax_folder = utility.create_module_folder(user_folder, 'pneumothorax')
                research_folder = utility.create_research_folder(pneumothorax_folder)

                # Rename and save the file
                filename = secure_filename(file.filename)
                filepath = os.path.join(research_folder, 'input_image.jpg')
                file.save(filepath)

                try:
                    # Process the image
                    original_image, mask_image = predict_pneumothorax(pneumothorax_model, filepath)

                    # Save the original and processed images
                    original_image_path = os.path.join(research_folder, 'input_image.jpg')
                    mask_image_path = os.path.join(research_folder, 'mask_image.jpg')
                    original_image.save(original_image_path)
                    mask_image.save(mask_image_path)

                    # Convert images for display
                    buffered_original = BytesIO()
                    original_image.save(buffered_original, format='JPEG')
                    original_image_data = base64.b64encode(buffered_original.getvalue()).decode('utf-8')

                    buffered_mask = BytesIO()
                    mask_image.save(buffered_mask, format='JPEG')
                    mask_image_data = base64.b64encode(buffered_mask.getvalue()).decode('utf-8')

                    # Log the research
                    new_log = ResearchLog(username=current_user.username, research_name='Pneumothorax Prediction',
                                          user_id=current_user.id)
                    db.session.add(new_log)
                    db.session.commit()

                    return render_template(
                        '/pneumothorax.html',
                        upload_status="Image processed successfully!",
                        original_image_data=original_image_data,
                        mask_image_data=mask_image_data
                    )

                except ValueError as e:
                    flash('Error processing the image. Please check the file format or content.', 'danger')
                    return redirect(request.url)

            else:
                flash('Invalid form submission.', 'danger')
                return redirect(request.url)

        return render_template('/pneumothorax.html', upload_status="", user_id=current_user.id)
