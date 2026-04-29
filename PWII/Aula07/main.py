from flask import Flask, render_template, request
import math
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import DataError, PendingRollbackError

engine = create_engine("mysql+pymysql://root:@localhost/pw2")
Session = sessionmaker(bind=engine)

Base = declarative_base()

class Usuario(Base):
    __tablename__ ='usuarios'
    id = Column(Integer, primary_key=True, autoincrement=True)
    login = Column(String(20), nullable = False)
    senha = Column(String(10), nullable = False)
    nome = Column(String(50), nullable = False)

class Produto(Base):
    __tablename__ = "produto"
    id = Column(Integer, primary_key=True, autoincrement=True)
    codigo = Column(String(20), nullable= False)
    descricao = Column(String(100), nullable=False)
    preco = Column(Float, nullable=False)

Base.metadata.create_all(engine)

app = Flask(__name__)
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/produtos/salvar", methods=["POST"])
def salvarProduto():
    msg = None
    prd = Produto()
    try:
        session = Session()
        codigo = request.form.get("codigo")
        descricao = request.form.get("descricao")
        preco = request.form.get("preco")
        prd.codigo = codigo.strip()
        prd.descricao = descricao.strip()

        if len(prd.codigo) > 20:
            raise ValueError("O código do produto deve conter no máximo 20 caracteres.")
        if len(prd.descricao) > 100:
            raise ValueError("A descrição do produto deve conter no máximo 100 caracteres.")
        try:
            prd.preco = float(preco)
        except ValueError:
            raise ValueError("O preço do produto deve ser um número válido.")
        session.add(prd)
        session.commit()
        return render_template("cadproduto.html",
        msg="Salvo com sucesso!", produto=Produto(codigo="", descricao="", preco=0.00))
    except ValueError as e:
        msg = e.args[0]
        prd.preco = preco
    return render_template("cadproduto.html", msg=msg, produto=prd)

@app.route("/listprodutos")
def listprodutos():
    session = Session()
    produtos = session.query(Produto).all()
    return render_template("listprodutos.html", 
    produtos=produtos)

@app.route("/cadprodutos")
def cadprodutos():
    return render_template("cadproduto.html", 
    produto=Produto(codigo="",descricao="", preco=0.0))

@app.route("/home")
def home():
    return render_template("home.html")

@app.route("/sobre")
def sobre():
    return render_template("sobre.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/contato")
def contato():
    return render_template("contato.html")

@app.route("/user/new")
def new_user():
    return render_template("newuser.html")

@app.route("/user/update/<int:id>")
def update_user(id):
    session = Session()
    user = session.query(Usuario).filter(Usuario.id == id).first()
    return render_template("updateuser.html", user=user)

@app.route("/user/delete/<int:id>" , methods=["GET"])
def delete_user(id):
    session = Session()
    user = session.query(Usuario).filter(Usuario.id == id).first()
    session.delete(user)
    session.commit()
    return list_user(msg="Usuário deletado com sucesso!");

@app.route("/produto/delete/<int:id>" , methods=["GET"])
def delete_produto(id):
    session = Session()
    p = session.query(Produto).filter(Produto.id == id).first()
    session.delete(p)
    session.commit()
    return listprodutos()
 
@app.route("/user/update", methods=["POST"])
def update_user_do():
    msg = None
    try:
        session = Session()
        id = request.form.get("id");
        nome = request.form.get("nome")
        senha = request.form.get("senha")
        login = request.form.get("login")
        csenha = request.form.get("csenha")
        user = session.query(Usuario).filter(Usuario.id == id).first()
        if not user:
            raise ValueError("Usuário não encontrado.")
        user.nome = nome
        user.senha = senha
        user.login = login
        user.csenha = csenha
        validate_user_data(user)
        session.commit()
        return list_user(msg="Usuário atualizado com sucesso!");
    except ValueError as e:
        msg = e.args[0]
    except DataError as e:
        msg = "Erro de transação pendente. Realizando rollback."
        session.rollback()
    except PendingRollbackError  as e:
        msg = "Erro de transação pendente. Realizando rollback."
    return render_template("updateuser.html", user=user, error=msg)

@app.route("/user/list")
def list_user(msg=None):
    list = Session().query(Usuario).all();
    return render_template("userlist.html", list=list, msg=msg)

def validate_user_data(Usuario):
    if len(Usuario.login) > 20:
        raise ValueError("O login do usuário deve conter no máximo 20 caracteres.")
    if len(Usuario.senha) > 10:
        raise ValueError("A senha do usuário deve conter no máximo 10 caracteres.")
    if len(Usuario.nome) > 50:
        raise ValueError("O nome do usuário deve conter no máximo 50 caracteres.")
    if not Usuario.login.strip():
        raise ValueError("O login do usuário não pode ser vazio.")
    if not Usuario.senha.strip():
        raise ValueError("A senha do usuário não pode ser vazia.")
    if not Usuario.nome.strip():
        raise ValueError("O nome do usuário não pode ser vazio.")
    if Usuario.senha != Usuario.csenha:
        raise ValueError("A senha e a confirmação de senha devem ser iguais.")
    

@app.route("/user/save", methods=["POST"])
def save_user():
    msg = None
    try:
        session = Session()
        nome = request.form.get("nome")
        senha = request.form.get("senha")
        login = request.form.get("login")
        csenha = request.form.get("csenha")
        user = Usuario()
        user.nome = nome
        user.senha = senha
        user.login = login
        user.csenha = csenha
        validate_user_data(user)
        session.add(user)
        session.commit()
        msg = "Usuário cadastrado com sucesso!"
    
    except ValueError as e:
        msg = e.args[0]
    except DataError as e:
        msg = "Erro ao cadastrar usuário. Verifique os dados e tente novamente."
        session.rollback()
    except PendingRollbackError  as e:
        msg = "Erro ao cadastrar usuário. Verifique os dados e tente novamente."
    return render_template("newuser.html", error=msg)

@app.route("/login", methods=["GET", "POST"])
def login():
    session = Session()
    a = request.form.get("nome")
    b = request.form.get("senha")
    user = session.query(Usuario).filter(Usuario.login==a,
     Usuario.senha==b).first()
    print(user)
    if user:
        return render_template("dashboard.html")
    else:
        return render_template("index.html", error="Credenciais inválidas")

if ( __name__ == "__main__"):
    app.run(debug=True, port=5001)