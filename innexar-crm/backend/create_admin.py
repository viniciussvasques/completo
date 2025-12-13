#!/usr/bin/env python3
"""
Script para criar usuário admin no banco de dados Innexar CRM
"""
import asyncio
import sys
import os
from datetime import datetime

# Adicionar o diretório do projeto ao path
sys.path.append('/app')

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import text
from passlib.hash import bcrypt

async def create_admin():
    # Usar a URL do banco dentro do container
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+asyncpg://postgres:postgres@crm-postgres/innexar_crm')
    engine = create_async_engine(DATABASE_URL)

    async with AsyncSession(engine) as session:
        try:
            print("🔧 Criando usuário admin...")

            # Hash da senha
            hashed_password = bcrypt.hash('admin123')

            # Inserir usuário admin
            await session.execute(text('''
                INSERT INTO users (email, password_hash, full_name, role, is_active, created_at, updated_at)
                VALUES (:email, :password, :name, :role, :active, :created_at, :updated_at)
                ON CONFLICT (email) DO NOTHING
            '''), {
                'email': 'admin@innexar.app',
                'password': hashed_password,
                'name': 'Administrador Innexar',
                'role': 'admin',
                'active': True,
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            })

            await session.commit()
            print('✅ Usuário admin criado com sucesso!')
            print('📧 Email: admin@innexar.app')
            print('🔑 Senha: admin123')

            # Verificar se foi criado
            result = await session.execute(text('SELECT COUNT(*) FROM users WHERE role = \'admin\' AND is_active = true'))
            count = result.scalar()
            print(f'👥 Admins ativos no sistema: {count}')

        except Exception as e:
            print(f'❌ Erro ao criar admin: {e}')
            print(f'🔍 Detalhes: {str(e)}')
            await session.rollback()
            return False

    return True

if __name__ == '__main__':
    success = asyncio.run(create_admin())
    if success:
        print("\n🎉 ADMIN CRIADO! Agora reinicie o backend:")
        print("docker compose restart crm-backend")
    else:
        print("\n❌ FALHA ao criar admin!")
        sys.exit(1)

