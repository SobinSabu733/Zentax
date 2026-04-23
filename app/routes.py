from flask import Blueprint, jsonify, request, current_app, send_file, redirect
from flask_jwt_extended import jwt_required, get_jwt_identity
from .models import db, TaxReturn, Document  # Ensure Document is imported
import os
from werkzeug.utils import secure_filename

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    return redirect("http://localhost:8501")  # Redirect to Streamlit UI

@main_bp.route('/tax-return', methods=['POST'])
@jwt_required()
def submit_tax_return():
    current_user_id = get_jwt_identity()
    data = request.get_json()

    tax_return = TaxReturn(
        user_id=current_user_id,
        assessment_year=data['assessment_year'],
        gross_salary=data.get('gross_salary', 0),
        rental_income=data.get('rental_income', 0),
        other_income=data.get('other_income', 0),
        total_deductions=data.get('total_deductions', 0)
    )

    tax_return.net_taxable_income = (
        tax_return.gross_salary + 
        tax_return.rental_income + 
        tax_return.other_income - 
        tax_return.total_deductions
    )

    tax_return.calculate_tax()

    db.session.add(tax_return)
    db.session.commit()

    return jsonify({
        'message': 'Tax return submitted successfully',
        'tax_payable': tax_return.tax_payable
    }), 201

@main_bp.route('/upload-document', methods=['POST'])
@jwt_required()
def upload_document():
    current_user_id = get_jwt_identity()

    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    document_type = request.form.get('document_type')
    assessment_year = request.form.get('assessment_year')

    if not file.filename or not document_type or not assessment_year:
        return jsonify({'error': 'Missing required fields'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400

    try:
        filename = secure_filename(file.filename)
        upload_folder = os.path.join(
            current_app.config['UPLOAD_FOLDER'],
            str(current_user_id)
        )

        os.makedirs(upload_folder, exist_ok=True)

        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)

        document = Document(
            user_id=current_user_id,
            filename=filename,
            document_type=document_type,
            assessment_year=assessment_year,
            file_path=file_path
        )

        db.session.add(document)
        db.session.commit()

        return jsonify({'message': 'Document uploaded successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@main_bp.route('/documents', methods=['GET'])
@jwt_required()
def get_documents():
    current_user_id = get_jwt_identity()
    
    documents = Document.query.filter_by(user_id=current_user_id).all()
    return jsonify([doc.to_dict() for doc in documents]), 200

@main_bp.route('/document/<int:document_id>', methods=['GET'])
@jwt_required()
def get_document(document_id):
    current_user_id = get_jwt_identity()

    document = Document.query.filter_by(
        id=document_id,
        user_id=current_user_id
    ).first()

    if not document:
        return jsonify({'error': 'Document not found'}), 404

    try:
        return send_file(document.file_path)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/document/<int:document_id>', methods=['DELETE'])
@jwt_required()
def delete_document(document_id):
    current_user_id = get_jwt_identity()

    document = Document.query.filter_by(
        id=document_id,
        user_id=current_user_id
    ).first()

    if not document:
        return jsonify({'error': 'Document not found'}), 404

    try:
        if os.path.exists(document.file_path):
            os.remove(document.file_path)

        db.session.delete(document)
        db.session.commit()

        return jsonify({'message': 'Document deleted successfully'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS