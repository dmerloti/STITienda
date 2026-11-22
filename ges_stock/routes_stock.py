
from flask import Blueprint, render_template, request, session, redirect, flash, url_for
from database import get_db_connection
from ges_seguridad.routes_seguridad import login_required
from decimal import Decimal, InvalidOperation
import json

stock_bp = Blueprint('stock', __name__)

# =====================================================
# EXISTENCIAS - LISTADO
# =====================================================
@stock_bp.route('/stock/existencias')
@login_required
def existencias():

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # Listado de articulos
        cursor.execute("""
            SELECT
                a.id,
                a.codigo,
                a.concepto,
                a.existencia,
                a.puntoReposicion,
                a.idrubro,
                r.concepto AS rubro
            FROM articulos a
            LEFT JOIN articulos_rubros r
                ON a.idrubro = r.id
            ORDER BY a.concepto
        """)

        articulos = cursor.fetchall()

        # Rubros para el filtro
        cursor.execute("""
            SELECT id, concepto
            FROM articulos_rubros
            WHERE activo = 1
            ORDER BY concepto
        """)

        rubros = cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

    return render_template(
        'stock/existencias.html',
        articulos=articulos,
        rubros=rubros
    )


# =====================================================
# EXISTENCIAS - GRABAR
# =====================================================
@stock_bp.route('/stock/existencias/grabar', methods=['POST'])
@login_required
def grabar_existencias():

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        datos = json.loads(request.form.get('existencias_json', '[]'))

        if not isinstance(datos, list) or not datos:
            flash('No hay articulos visibles para grabar.', 'warning')
            return redirect(url_for('stock.existencias'))

        actualizados = 0

        for articulo in datos:

            id_articulo = int(articulo['id'])
            existencia = Decimal(str(articulo['existencia']))

            if not existencia.is_finite() or existencia < 0:
                raise ValueError('La existencia debe ser un numero valido mayor o igual a cero.')

            cursor.execute("""
                UPDATE articulos
                SET existencia = %s
                WHERE id = %s
            """, (existencia, id_articulo))

            actualizados += cursor.rowcount

        conn.commit()

        flash(
            f'Se grabaron correctamente las existencias de {actualizados} articulos.',
            'success'
        )

    except (ValueError, InvalidOperation, TypeError, KeyError, json.JSONDecodeError):
        conn.rollback()
        flash('Error: revisa los valores de existencia ingresados.', 'danger')

    except Exception as e:
        conn.rollback()
        flash(f'Error al grabar las existencias: {str(e)}', 'danger')

    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('stock.existencias'))
