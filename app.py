import math
import io
from flask import Flask, render_template, request, send_file
from scipy.stats import t
from fpdf import FPDF
from datetime import datetime

app = Flask(__name__)


def formatar_numero(numero):
    if numero == 0: return "0"

    if abs(numero) < 1e-8:
        return "{:.4e}".format(numero).replace('.', ',')

    numero_arredondado = round(numero, 8)
    return "{:g}".format(numero_arredondado).replace('.', ',')


def obter_k(graus_liberdade, escolha_k_inf):
    if graus_liberdade == "∞" or (isinstance(graus_liberdade, float) and (math.isinf(graus_liberdade) or graus_liberdade > 10000)):
        return float(escolha_k_inf)

    return float(t.ppf(1 - (1 - 0.9545) / 2, float(graus_liberdade)))

@app.route('/', methods=['GET', 'POST'])
def principal():
    if request.method == 'POST':
        grandeza = request.form.get('grandeza')
        unidade = request.form.get('unidade')
        quantidade_a = request.form.get('quantidade_a')
        escolha_k_inf = request.form.get('escolha_k_inf')

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(190, 10, f"Calculo de Incerteza: {grandeza}", ln=True, align='C')
        pdf.set_font("Arial", size=10)
        pdf.cell(190, 10, f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", ln=True, align='C')
        pdf.ln(5)

        if quantidade_a == "1":
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(190, 8, "Valores Encontrados:", ln=True)
            pdf.set_font("Arial", size=10)
            leituras_objeto = [float(x.replace(',', '.')) for x in request.form.get('leituras_objeto').splitlines() if x.strip()]
            for v in leituras_objeto: pdf.cell(190, 5, formatar_numero(v), ln=True)
        else:
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(190, 8, "Valores Encontrados Padrao:", ln=True)
            pdf.set_font("Arial", size=10)
            leituras_padrao = [float(x.replace(',', '.')) for x in request.form.get('leituras_padrao').splitlines() if x.strip()]
            for v in leituras_padrao: pdf.cell(190, 5, formatar_numero(v), ln=True)
            pdf.ln(2)
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(190, 8, "Valores Encontrados Objeto:", ln=True)
            pdf.set_font("Arial", size=10)
            leituras_objeto = [float(x.replace(',', '.')) for x in request.form.get('leituras_objeto_dupla').splitlines() if x.strip()]
            for v in leituras_objeto: pdf.cell(190, 5, formatar_numero(v), ln=True)

        pdf.ln(5)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(190, 8, "Incertezas Tipo B indicadas:", ln=True)
        pdf.set_font("Arial", size=10)
        nomes_b = request.form.getlist('nome_b[]')
        valores_b = request.form.getlist('valor_b[]')
        distribuicoes_b = request.form.getlist('distribuicao_b[]')
        manuais_b = request.form.getlist('divisor_manual_b[]')

        nomes_divisores = {"1": "Normal (2)", "2": "Retangular (sqrt 3)", "3": "Triangular (sqrt 6)",
                          "4": "Digital (sqrt 12)", "5": "Manual"}
        valores_divisores = {"1": 2.0, "2": math.sqrt(3), "3": math.sqrt(6), "4": math.sqrt(12)}

        fontes_tipo_b = []
        for i in range(len(valores_b)):
            if valores_b[i].strip():
                valor = float(valores_b[i].replace(',', '.'))
                dist = distribuicoes_b[i]
                divisor = float(manuais_b[i].replace(',', '.')) if dist == "5" else valores_divisores[dist]
                fontes_tipo_b.append({'v': valor, 'd': divisor, 'u': valor / divisor})
                pdf.cell(190, 5, f"Ub{i + 1}: {nomes_b[i]}", ln=True)
                pdf.cell(190, 5, f"Valor: {formatar_numero(valor)} {unidade}", ln=True)
                pdf.cell(190, 5, f"Tipo: {nomes_divisores[dist]}", ln=True)
                pdf.ln(2)

        def calcular_ua_detalhado(lista, titulo):
            pdf.ln(5)
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(190, 8, f"{titulo}:", ln=True)
            pdf.set_font("Arial", 'I', 10)
            pdf.cell(190, 5, "Ua = ((sqrt((xi-media)^2)/(n-1))/sqrt(n))", ln=True)
            pdf.ln(2)
            pdf.set_font("Arial", size=10)
            n = len(lista)
            media = sum(lista) / n
            soma_quadrados = 0
            for v in lista:
                diferenca = v - media
                quadrado = diferenca ** 2
                soma_quadrados += quadrado
                pdf.cell(190, 5, f"{formatar_numero(v)} - {formatar_numero(media)} = {formatar_numero(diferenca)}", ln=True)
                pdf.cell(190, 5, f"{formatar_numero(diferenca)}^2 = {formatar_numero(quadrado)}", ln=True)
                pdf.ln(1)

            parte1 = soma_quadrados / (n - 1)
            parte2 = math.sqrt(parte1)
            ua = parte2 / math.sqrt(n)
            pdf.cell(190, 5, f"{formatar_numero(soma_quadrados)} / {n - 1} = {formatar_numero(parte1)}", ln=True)
            pdf.cell(190, 5, f"sqrt({formatar_numero(parte1)}) = {formatar_numero(parte2)}", ln=True)
            pdf.cell(190, 5, f"{formatar_numero(parte2)} / sqrt({n}) = {formatar_numero(ua)}", ln=True)
            pdf.set_font("Arial", 'B', 10)
            pdf.cell(190, 6, f"Ua = {formatar_numero(ua)} {unidade}", ln=True)
            return ua, (ua ** 4 / (n - 1))

        if quantidade_a == "1":
            ua_total, veff_a_parte = calcular_ua_detalhado(leituras_objeto, "Incerteza Tipo A")
        else:
            ua1, v_parte1 = calcular_ua_detalhado(leituras_padrao, "Incerteza Tipo A Padrao")
            ua2, v_parte2 = calcular_ua_detalhado(leituras_objeto, "Incerteza Tipo A Objeto")
            ua_total = math.sqrt(ua1 ** 2 + ua2 ** 2)
            veff_a_parte = v_parte1 + v_parte2

        pdf.ln(5)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(190, 8, "Incerteza Tipo B Total:", ln=True)
        pdf.set_font("Arial", 'I', 10)
        pdf.cell(190, 5, "Ubt = sqrt((Ubi/tipo)^2)", ln=True)
        pdf.ln(2)
        pdf.set_font("Arial", size=10)
        soma_quadrados_b = 0
        for item in fontes_tipo_b:
            quadrado_bi = item['u'] ** 2
            soma_quadrados_b += quadrado_bi
            pdf.cell(190, 5, f"{formatar_numero(item['v'])} / {formatar_numero(item['d'])} = {formatar_numero(item['u'])}", ln=True)
            pdf.cell(190, 5, f"{formatar_numero(item['u'])}^2 = {formatar_numero(quadrado_bi)}", ln=True)
            pdf.ln(1)
        ubt = math.sqrt(soma_quadrados_b)
        pdf.cell(190, 5, f"sqrt({formatar_numero(soma_quadrados_b)}) = {formatar_numero(ubt)}", ln=True)
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(190, 6, f"Ubt = {formatar_numero(ubt)} {unidade}", ln=True)

        pdf.ln(5)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(190, 8, "Incerteza Combinada:", ln=True)
        pdf.set_font("Arial", 'I', 10)
        pdf.cell(190, 5, "Uc = sqrt(Ua^2 + Ubt^2)", ln=True)
        pdf.ln(2)
        pdf.set_font("Arial", size=10)
        uc = math.sqrt(ua_total ** 2 + ubt ** 2)
        pdf.cell(190, 5, f"{formatar_numero(ua_total)}^2 = {formatar_numero(ua_total ** 2)}", ln=True)
        pdf.cell(190, 5, f"{formatar_numero(ubt)}^2 = {formatar_numero(ubt ** 2)}", ln=True)
        pdf.cell(190, 5, f"sqrt({formatar_numero(ua_total ** 2 + ubt ** 2)}) = {formatar_numero(uc)}", ln=True)
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(190, 6, f"Uc = {formatar_numero(uc)} {unidade}", ln=True)

        pdf.ln(5)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(190, 8, "Determinacao do Grau de Liberdade Efetivo:", ln=True)
        pdf.set_font("Arial", 'I', 10)
        if quantidade_a == "1":
            pdf.cell(190, 5, "Veff = Uc^4 / (Ua^4 / (n-1))", ln=True)
        else:
            pdf.cell(190, 5, "Veff = Uc^4 / ((Ua1^4/(n1-1)) + (Ua2^4/(n2-1)))", ln=True)
        pdf.ln(2)
        pdf.set_font("Arial", size=10)

        veff = (uc ** 4 / veff_a_parte) if veff_a_parte > 0 else float('inf')
        k = obter_k(veff, escolha_k_inf)

        pdf.cell(190, 5, f"{formatar_numero(uc)}^4 = {formatar_numero(uc ** 4)}", ln=True)
        if quantidade_a == "1":
            pdf.cell(190, 5, f"{formatar_numero(ua_total)}^4 = {formatar_numero(ua_total ** 4)}", ln=True)
        else:
            n_padrao = len(leituras_padrao)
            n_objeto = len(leituras_objeto)
            pdf.cell(190, 5, f"Padrão: {formatar_numero(ua1)}^4 / ({n_padrao}-1) = {formatar_numero(v_parte1)}", ln=True)
            pdf.cell(190, 5, f"Objeto: {formatar_numero(ua2)}^4 / ({n_objeto}-1) = {formatar_numero(v_parte2)}", ln=True)
            pdf.cell(190, 5, f"Soma = {formatar_numero(veff_a_parte)}", ln=True)

        v_texto = "Infinito" if (math.isinf(veff) or veff > 1000000) else formatar_numero(veff)
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(190, 6, f"veff = {v_texto} -> k = {formatar_numero(k)}", ln=True)

        pdf.ln(5)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(190, 8, "Determinacao da Incerteza Combinada Expandida:", ln=True)
        pdf.set_font("Arial", 'I', 10)
        pdf.cell(190, 5, "Uce = k x Uc", ln=True)
        pdf.ln(2)
        pdf.set_font("Arial", size=10)
        uce = k * uc
        pdf.cell(190, 5, f"{formatar_numero(k)} x {formatar_numero(uc)} = {formatar_numero(uce)}", ln=True)
        pdf.ln(5)
        pdf.set_font("Arial", 'B', 14)
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(190, 12, f"Uce = {formatar_numero(uce)} {unidade}", border=1, ln=True, align='C', fill=True)

        output = io.BytesIO()
        pdf_out = pdf.output(dest='S').encode('latin-1')
        output.write(pdf_out)
        output.seek(0)

        nome_arquivo = f"calculo_{grandeza}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.pdf"
        return send_file(output, as_attachment=True, download_name=nome_arquivo, mimetype='application/pdf')


    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)