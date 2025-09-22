import mysql.connector
from flask import jsonify
import re
import random
from config import db_config  # Asegúrate de tener este archivo con tu configuración

def get_db_connection():
    return mysql.connector.connect(**db_config)

def validar_email(email):
    # Expresión regular para validar correos de Gmail, Hotmail y otros conocidos
    patrones = [
        r'^[a-zA-Z0-9._%+-]+@gmail\.com$',
        r'^[a-zA-Z0-9._%+-]+@hotmail\.com$',
        r'^[a-zA-Z0-9._%+-]+@outlook\.com$',
        r'^[a-zA-Z0-9._%+-]+@yahoo\.com$'
    ]
    return any(re.match(patron, email) for patron in patrones)

def enviar_codigo_recuperacion(email):
    if not email:
        return jsonify({'success': False, 'message': 'El correo es requerido.'}), 400

    if not validar_email(email):
        return jsonify({'success': False, 'message': 'El correo debe ser de un proveedor válido (Gmail, Hotmail, etc.).'}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT * FROM usuario WHERE Email = %s", (email,))
        usuario = cursor.fetchone()

        if usuario:
            codigo = str(random.randint(100000, 999999))
            cursor.execute("UPDATE usuario SET codigo_recuperacion = %s WHERE Email = %s", (codigo, email))
            conn.commit()

            # Aquí deberías implementar el envío del código al correo
            print(f"Código de recuperación enviado a: {email} - Código: {codigo}")
            return jsonify({'success': True, 'message': 'Código de recuperación enviado a tu correo.'})
        else:
            return jsonify({'success': False, 'message': 'El correo no se encuentra registrado.'}), 404

    except mysql.connector.Error as err:
        print(f"Error de base de datos: {err}")
        return jsonify({'success': False, 'message': 'Error en la base de datos.'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def actualizar_contrasena(email, nuevo_password):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        hashed_password = bcrypt.hashpw(nuevo_password.encode('utf-8'), bcrypt.gensalt())
        cursor.execute("UPDATE usuario SET Contraseña = %s WHERE Email = %s", (hashed_password.decode('utf-8'), email))
        conn.commit()
        return jsonify({'success': True, 'message': 'Contraseña actualizada con éxito.'})
    except mysql.connector.Error as err:
        print(f"Error de base de datos: {err}")
        return jsonify({'success': False, 'message': 'Error en la base de datos.'}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()