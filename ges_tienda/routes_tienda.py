from flask import Blueprint, render_template
from database import get_db_connection

tienda_bp = Blueprint('tienda', __name__)


# INDEX
@tienda_bp.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM articulos where oferta=1 order by concepto;")
    ofertas = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('index.html', ofertas=ofertas)


# TIENDA
@tienda_bp.route('/tienda/Tienda')
def tienda():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("""SELECT a.*, r.concepto AS rubro, t.recargoTarjeta
    FROM articulos a
    LEFT JOIN articulos_rubros r
        ON a.idrubro = r.id
    CROSS JOIN tablagral t
    where a.existencia>0 or oferta=1
    ORDER BY a.concepto;""")
    articulos = cursor.fetchall()
    
    cursor.execute("""
    SELECT recargotarjeta
    FROM tablagral
    LIMIT 1
    """)

    configuracion = cursor.fetchone()

    recargo_tarjeta = (
        configuracion['recargotarjeta']
        if configuracion and configuracion['recargotarjeta'] is not None
        else 0
    )

    # Rubros para el filtro
    cursor.execute("""
            SELECT id, concepto
            FROM articulos_rubros
            WHERE activo = 1
            ORDER BY concepto
        """)
    
    rubros = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template(
        'tienda.html',
        articulos=articulos,
        rubros=rubros,
        recargo_tarjeta=recargo_tarjeta
)