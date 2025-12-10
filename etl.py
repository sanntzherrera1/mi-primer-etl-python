import pandas as pd
import os
# Cargo los datos desde archivos CSV a DataFrames de pandas

df_orders = pd.read_csv('data/ecommerce_orders.csv')
df_order_items = pd.read_csv('data/ecommerce_order_items.csv')
df_customers = pd.read_csv('data/ecommerce_customers.csv')
df_products = pd.read_csv('data/ecommerce_products.csv')
df_inventory = pd.read_csv('data/ecommerce_inventory.csv')

df_categories = pd.read_csv('data/ecommerce_categories.csv')
df_promotions = pd.read_csv('data/ecommerce_promotions.csv')
df_reviews = pd.read_csv('data/ecommerce_reviews.csv')
df_suppliers = pd.read_csv('data/ecommerce_suppliers.csv')
df_warehouses = pd.read_csv('data/ecommerce_warehouses.csv')
df_brands = pd.read_csv('data/ecommerce_brands.csv')

# Exploro/Reviso los datos cargados de los df mas relevantes

print("Resumen:")
print(f"Orders: {len(df_orders)} filas , {len(df_orders.columns)} columnas")
print(f"Order Items: {len(df_order_items)} filas , {len(df_order_items.columns)} columnas")
print(f"Customers: {len(df_customers)} filas , {len(df_customers.columns)} columnas")
print(f"Products: {len(df_products)} filas, {len(df_products.columns)} columnas")
print("\n")

# Muestro info de los dataframes
#print(df_products.head(6))
#print(df_products.info)

# Reviso valores nulos por columna
print(df_orders.isnull().sum()) #promotion_id y notes son null

print(df_categories.isnull().sum()) #parent_category_id es null

# Devuelve True si hay al menos un dato nulo en todo el dataframe
# print(df_orders.isnull().values.any())

# Filtro algunos datos de ejemplo
#print(df_orders.loc[df_orders['total_amount'] < 1500])

#Reviso los nulls de orders con respecto a promociones
print(df_orders.loc[df_orders['promotion_id'].isnull()])
print(df_promotions)

#Concluyo que las ordenes pueden tener o no productos con promociones, no lo considero un error.
#No lo borraria ya que el ecommerce puede agregarlo en otro momento. Tiene un significado.
#Lo mismo para las notas (notes).


#Reezplazo los null por un valor 0 en parent_category_id
df_categories['parent_category_id'] = df_categories['parent_category_id'].fillna(0)

#Cambio el tipo de dato de parent_category_id a int
df_categories['parent_category_id'] = df_categories['parent_category_id'].astype(int)


#Ahora reemplzado los null de orders en promotion_id y notes
df_orders['promotion_id'] = df_orders['promotion_id'].fillna(0)
df_orders['promotion_id'] = df_orders['promotion_id'].astype(int)
df_orders['notes'] = df_orders['notes'].fillna('No hay notas')

df_orders_clean = df_orders.copy()

print(f"Después de limpiar los datos nulos: {df_orders_clean.head(10)}")
print(f"Después de limpiar los datos nulos: {df_promotions.head(10)}")

#Limpio los tipos de datos de Orders (fechas)
df_orders_clean['order_date'] = pd.to_datetime(df_orders_clean['order_date'])


#Armo unas consultas con respecto al negocio

# PREGUNTA 1: Top 5 clientes por gasto total
# Agrupamos por customer_id y sumamos total_amount
ventas_cliente = df_orders_clean.groupby('customer_id').agg({
  'total_amount': 'sum',
  'order_id': 'count'
}).rename(columns={'total_amount': 'total_gastado', 'order_id': 'cantidad_ordenes'})
ventas_cliente = ventas_cliente.sort_values('total_gastado', ascending=False)
print("🏆 Top 5 clientes:")
print(ventas_cliente.head())

# PREGUNTA 2: Producto más vendido
# Primero unimos orders con order_items para tener quantity
# Agrupamos por product_id y sumamos quantity
productos_vendidos = df_order_items.groupby('product_id')['quantity'].sum().sort_values(ascending=False)
print(f"\n📦 Producto más vendido: ID {productos_vendidos.idxmax()} ({productos_vendidos.max()} unidades)")

# PREGUNTA 3: Evolución mensual de ventas
# Agrupamos por mes y sumamos total_amount
df_orders_clean['mes'] = df_orders_clean['order_date'].dt.to_period('M')
ventas_mes = df_orders_clean.groupby('mes')['total_amount'].sum().reset_index()
ventas_mes.columns = ['mes', 'total_ventas']
print("\n📈 Ventas por mes:")
print(ventas_mes)

#FINalizo el ETL guardando los resultados en archivos CSV


# Guardo métricas en CSV
ventas_cliente.to_csv('output/ventas_por_cliente.csv', index=False)
ventas_mes.to_csv('output/ventas_por_mes.csv', index=False)

# Guardo datos limpios
df_orders_clean.to_csv('output/orders_clean.csv', index=False)

print("✅ Archivos CSV guardados en output/")




# Guardar en Parquet para optimizar espacio y velocidad
df_orders_clean.to_parquet('output/orders_clean.parquet', index=False)
# Intenta forzar la compresión Snappy

# Comparar tamaños
csv_size = os.path.getsize('output/orders_clean.csv') / 1024
parquet_size = os.path.getsize('output/orders_clean.parquet') / 1024

print(f"Tamaño CSV: {csv_size:.1f} KB")
print(f"Tamaño Parquet: {parquet_size:.1f} KB")
print(f"Parquet es {csv_size/parquet_size:.1f}x más chico")

# Fin del ETL pipeline
print("🏁 ETL completado exitosamente.")