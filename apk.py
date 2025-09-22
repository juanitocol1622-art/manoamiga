from flask import Flask, request, jsonify, render_template, redirect, url_for, send_from_directory
import mysql.connector
import bcrypt
import smtplib
import random
import re
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)

# Ruta para mostrar la página de recuperación de contraseña
@app.route('/actcontraseña.html')
def act_contrasena_page():
    return render_template('actcontraseña.html')
//a
@app.route('/registro.html')
def registro_page():
    return render_template('registro.html')

# login
@app.route('/login.html')
def login_page():
    return render_template('login.html')

# Configuración de la base de datos
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Asegúrate de colocar tu contraseña aquí
    'database': 'mano'
}

def get_db_connection():
    """Establece y devuelve una conexión a la base de datos."""
    conn = mysql.connector.connect(**db_config)
    return conn

def validar_email(email):
    """Valida si el correo es de un dominio permitido."""
    dominios_permitidos = ['gmail.com', 'hotmail.com', 'outlook.com', 'yahoo.com']
    patron = r'^[a-zA-Z0-9._%+-]+@(' + '|'.join(dominios_permitidos) + r')$'
    return re.match(patron, email) is not None

def enviar_codigo_recuperacion(email):
    if not email:
        return jsonify({'success': False, 'message': 'El correo es requerido.'}), 400

    if not validar_email(email):
        return jsonify({'success': False, 'message': 'El correo debe ser de un dominio permitido (gmail, hotmail, etc.).'}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT * FROM usuario WHERE Email = %s", (email,))
        usuario = cursor.fetchone()

        if usuario:
            # Generar código aleatorio de 6 dígitos
            codigo = str(random.randint(100000, 999999))

            # Guardar el código en la base de datos
            cursor.execute("UPDATE usuario SET codigo_recuperacion = %s WHERE Email = %s", (codigo, email))
            conn.commit()

            # Configuración de correo
            remitente = 'ayudamanoamiga@gmail.com'  # Cambia por tu correo
            password = 'tcpy qzyv hbnr dcxc'  # Cambia por tu contraseña de aplicación
            destinatario = email
            asunto = 'Recuperación de contraseña ManoAmiga'
            cuerpo = f'Hola, tu código de recuperación es: {codigo}'

            # Crear mensaje
            mensaje = MIMEMultipart()
            mensaje['From'] = remitente
            mensaje['To'] = destinatario
            mensaje['Subject'] = asunto
            mensaje.attach(MIMEText(cuerpo, 'plain'))

            try:
                servidor = smtplib.SMTP('smtp.gmail.com', 587)
                servidor.starttls()
                servidor.login(remitente, password)
                servidor.sendmail(remitente, destinatario, mensaje.as_string())
                servidor.quit()
                print(f"Código enviado a {email}: {codigo}")
                return jsonify({'success': True, 'message': 'Código de recuperación enviado a tu correo.'})
            except Exception as e:
                print(f"Error enviando correo: {e}")
                return jsonify({'success': False, 'message': 'No se pudo enviar el correo.'}), 500
        else:
            return jsonify({'success': False, 'message': 'El correo no se encuentra registrado.'}), 404
    except mysql.connector.Error as err:
        print(f"Error de base de datos: {err}")
        return jsonify({'success': False, 'message': 'Error en la base de datos.'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()

@app.route('/actcontraseña', methods=['POST'])
def recuperar_contrasena():
    email = request.form.get('email')
    return enviar_codigo_recuperacion(email)
@app.route('/')
@app.route('/Index.html')
def index_page():
    return render_template('Index.html')

# Ruta adicional para /index.html (minúscula)
@app.route('/index.html')
def index_html_page():
    return render_template('Index.html')

#usuario

@app.route('/Usuario.html')
def usu_page():
    return render_template('Usuario.html')

#administrador

@app.route('/administrador.html')
def admi_page():
    return render_template('/administrador.html')

# vendedor



@app.route('/Vendedor.html')
def vent_page():
    return render_template('/Vendedor.html')

@app.route('/Validar_vendedor.html')
def vent1_page():
    return render_template('/Validar_vendedor.html')


@app.route('/Validar_vendedor-2.html')
def vent2_page():
    return render_template('/Validar_vendedor-2.html')

@app.route('/Validar_vendedor-3.html')
def vent3_page():
    return render_template('/Validar_vendedor-3.html')

# Comprador

@app.route('/comprador.html')
def com1_page():
    return render_template('/comprador.html')

@app.route('/Validar_comprador.html')
def com_page():
    return render_template('/Validar_comprador.html')

@app.route('/Validar_comprador-2.html')
def com_2page():
    return render_template('/Validar_comprador-2.html')

@app.route('/Validar_comprador-3.html')
def com3_page():
    return render_template('/Validar_comprador-3.html')

@app.route('/verificar_codigo', methods=['POST'])
def verificar_codigo():
    email = request.form.get('email')
    codigo_ingresado = request.form.get('codigo')
    nueva_contrasena = request.form.get('nueva_contrasena')

    if not all([email, codigo_ingresado, nueva_contrasena]):
        return jsonify({'success': False, 'message': 'Todos los campos son obligatorios.'}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT codigo_recuperacion FROM usuario WHERE Email = %s", (email,))
        usuario = cursor.fetchone()

        if usuario and usuario[0] == codigo_ingresado:
            # Actualizar la contraseña
            hashed_password = bcrypt.hashpw(nueva_contrasena.encode('utf-8'), bcrypt.gensalt())
            cursor.execute("UPDATE usuario SET Contraseña = %s WHERE Email = %s", (hashed_password.decode('utf-8'), email))
            conn.commit()
            return jsonify({'success': True, 'message': 'Contraseña actualizada exitosamente. Puedes iniciar sesión.'}), 200
        else:
            return jsonify({'success': False, 'message': 'Código incorrecto o el correo no está registrado.'}), 400
    except mysql.connector.Error as err:
        print(f"Error de base de datos: {err}")
        return jsonify({'success': False, 'message': 'Error en la base de datos.'}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()

@app.route('/register', methods=['POST'])
def register():
    nombres = request.form.get('nombre')
    apellidos = request.form.get('apellido')
    email = request.form.get('correo')
    contrasena = request.form.get('contraseña')
    confirm_contrasena = request.form.get('confirmar-contrasena')
   
    # Validar que todos los campos obligatorios estén presentes
    if not all([nombres, apellidos, email, contrasena, confirm_contrasena]):
        return jsonify({'message': 'Todos los campos son obligatorios.'}), 400


    if contrasena != confirm_contrasena:
        return jsonify({'message': 'Las contraseñas no coinciden.'}), 400


    try:
        conn = get_db_connection()
        cursor = conn.cursor()


        # Verificar si el correo ya existe
        cursor.execute("SELECT * FROM usuario WHERE Email = %s", (email,))
        if cursor.fetchone():
            return jsonify({'message': 'Este correo ya está registrado.'}), 409
       
        # Generar el hash de la contraseña
        hashed_password = bcrypt.hashpw(contrasena.encode('utf-8'), bcrypt.gensalt())


        # Insertar el nuevo usuario en la tabla 'usuario'
        sql_usuario = "INSERT INTO usuario (Nombres, Apellidos, Email, Contraseña, Rol, Estado) VALUES (%s, %s, %s, %s, %s, %s)"
        values_usuario = (nombres, apellidos, email, hashed_password.decode('utf-8'), 'Usuario', 'Activo')
        cursor.execute(sql_usuario, values_usuario)
        conn.commit()
       
        return redirect(url_for('login_page'))


    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return jsonify({'message': 'Ocurrió un error en la base de datos.'}), 500
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()



@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('correo')
    contrasena = request.form.get('contraseña')

    if not all([email, contrasena]):
        return jsonify({'message': 'Todos los campos son obligatorios.'}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Contraseña FROM usuario WHERE Email = %s", (email,))
        user_data = cursor.fetchone()

        if user_data:
            hashed_password_from_db = user_data[0].encode('utf-8')
            if bcrypt.checkpw(contrasena.encode('utf-8'), hashed_password_from_db):
                return redirect(url_for('usu_page'))
            else:
                return jsonify({'message': 'Correo o contraseña incorrectos.'}), 401
        else:
            return jsonify({'message': 'Correo o contraseña incorrectos.'}), 401
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return jsonify({'message': 'Ocurrió un error en la base de datos.'}), 500
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == '__main__':
    app.run(debug=True)