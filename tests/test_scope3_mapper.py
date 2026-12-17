import sqlite3,os
SQL=open(os.path.join(os.path.dirname(__file__),"..","tools","scope3_mapper.sql")).read()
def db():
    con=sqlite3.connect(":memory:"); con.executescript(SQL); return con
def test_fifteen_categories_split_8_7():
    con=db(); rows=con.execute("SELECT stream,COUNT(*) FROM scope3_categories GROUP BY stream").fetchall()
    assert dict(rows)=={"upstream":8,"downstream":7}
def test_keyword_mapping():
    con=db(); con.executemany("INSERT INTO spend_lines(description,amount) VALUES(?,?)",
        [("Flight to client site",900),("Office waste collection",200),("Franchise royalties ops",5000),("Mystery spend",10)])
    got=dict(con.execute("SELECT description,mapped_category FROM mapped_spend").fetchall())
    assert got["Flight to client site"]==6 and got["Office waste collection"]==5
    assert got["Franchise royalties ops"]==14 and got["Mystery spend"] is None
def test_explicit_category_wins_over_null():
    con=db(); con.execute("INSERT INTO spend_lines(description,amount,category) VALUES('Cloud contract',100,1)")
    assert con.execute("SELECT mapped_category FROM mapped_spend").fetchone()[0]==1
