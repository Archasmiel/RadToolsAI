import pydicom
from flask import request, jsonify, Flask


def setup(app: Flask):

    @app.route('/extract_dates_and_gender', methods=['POST'])
    def extract_dates_and_gender():
        file = get_uploaded_file()
        if not file:
            return jsonify({'error': 'No file part or no selected file'}), 400

        if not is_valid_dicom_file(file):
            return jsonify({'error': 'Invalid file format. Only .dcm allowed.'}), 400

        try:
            birth_date, scan_date, gender = extract_dates_and_gender_from_dicom(file)
            return jsonify({'birth_date': birth_date, 'scan_date': scan_date, 'gender': gender})
        except ValueError as e:
            return jsonify({'error': str(e)}), 400

    def get_uploaded_file():
        if 'file' not in request.files:
            return None
        file = request.files['file']
        return file if file.filename else None

    def is_valid_dicom_file(file):
        return file.filename.endswith('.dcm')

    def extract_dates_and_gender_from_dicom(dicom_file):
        dcm_data = read_dicom_file(dicom_file)
        validate_dicom_attributes(dcm_data)

        birth_date = format_date(dcm_data.PatientBirthDate)
        scan_date = format_date(dcm_data.StudyDate)
        gender = format_gender(dcm_data.PatientSex)

        return birth_date, scan_date, gender

    def read_dicom_file(dicom_file):
        try:
            return pydicom.dcmread(dicom_file)
        except Exception as e:
            raise ValueError(f"Error reading DICOM file: {str(e)}")

    def validate_dicom_attributes(dcm_data):
        required_attributes = ['PatientBirthDate', 'StudyDate', 'PatientSex']
        for attr in required_attributes:
            if attr not in dcm_data:
                raise ValueError('DICOM file is missing required attributes.')

    def format_date(date_str):
        return f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}"

    def format_gender(gender):
        return 'male' if gender == 'M' else 'female'
