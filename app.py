# app.py
from flask import Flask, request, jsonify, render_template, send_file, abort
from thefuzz import process  # A importação continua a mesma
from PyPDF2 import PdfReader, PdfWriter
import json
import io

app = Flask(__name__)

# --- Carregamento dos dados (sem alterações) ---
try:
    with open('data.json', 'r', encoding='utf-8') as f:
        certificates = json.load(f)
    names_map = {cert['name']: cert['page'] for cert in certificates}
    print(f"{len(names_map)} certificados carregados com sucesso.")
except FileNotFoundError:
    print("ERRO CRÍTICO: Arquivo 'data.json' não encontrado. Execute o script 'extrator.py' primeiro.")
    names_map = {}

# --- Rota da página inicial (sem alterações) ---
@app.route('/')
def index():
    return render_template('index.html')

# --- ROTA 1: Para BUSCAR e retornar uma LISTA de nomes correspondentes ---
@app.route('/search')
def search():
    query = request.args.get('name', '').strip()
    
    if not query:
        return jsonify({"error": "O campo de nome não pode estar vazio."}), 400
    
    if not names_map:
        return jsonify({"error": "A lista de certificados não pode ser carregada no servidor."}), 500

    # --- A ÚNICA LINHA QUE MUDA É ESTA ---
    # CORREÇÃO: Usamos process.extractBests() em vez de process.extract()
    best_matches = process.extractBests(query, names_map.keys(), limit=10, score_cutoff=70)
    # --- FIM DA CORREÇÃO ---

    if not best_matches:
        return jsonify({"error": f"Nenhum certificado encontrado para '{query}'. Verifique o nome e tente novamente."}), 404

    results = [{"name": match[0]} for match in best_matches]
    return jsonify(results)

# --- ROTA 2: Para GERAR e ENVIAR o PDF (sem alterações) ---
@app.route('/certificate')
def get_certificate():
    exact_name = request.args.get('name', '').strip()
    
    if not exact_name:
        abort(400, "Um nome exato é necessário para gerar o certificado.")

    page_number = names_map.get(exact_name)
    
    if page_number is None:
        abort(404, "Certificado com este nome exato não foi encontrado no servidor.")

    try:
        pdf_reader = PdfReader('Certificados.pdf')
        pdf_writer = PdfWriter()
        pdf_writer.add_page(pdf_reader.pages[page_number - 1])

        packet = io.BytesIO()
        pdf_writer.write(packet)
        packet.seek(0)

        return send_file(
            packet, 
            mimetype='application/pdf', 
            as_attachment=False
        )
    except FileNotFoundError:
        abort(500, "O arquivo 'Certificados.pdf' principal não foi encontrado no servidor.")
    except Exception as e:
        abort(500, f"Ocorreu um erro inesperado ao processar o PDF: {e}")

# --- Inicia a aplicação (sem alterações) ---
if __name__ == '__main__':
    app.run(debug=True)