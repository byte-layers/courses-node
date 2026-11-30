import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { Injectable, NotFoundException } from '@nestjs/common';
import { CreateLoanDto } from './dto/create-loan.dto.js';
import { Loan } from './entities/loan.entity.js';

@Injectable()
export class LoansService {
  private readonly file = process.env.LOANS_FILE ?? join(process.cwd(), 'data', 'loans.json');

  private async load(): Promise<Loan[]> {
    try {
      return JSON.parse(await readFile(this.file, 'utf8')) as Loan[];
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code === 'ENOENT') return [];
      throw err;
    }
  }

  private async save(loans: Loan[]): Promise<void> {
    await mkdir(dirname(this.file), { recursive: true });
    await writeFile(this.file, JSON.stringify(loans, null, 2));
  }

  private fields(data: CreateLoanDto): Omit<Loan, 'id'> {
    const { title, borrower, dueDate, returned = false } = data;
    return { title, borrower, dueDate, returned };
  }

  async findAll(): Promise<Loan[]> {
    return this.load();
  }

  async findOne(id: number): Promise<Loan> {
    const loan = (await this.load()).find((l) => l.id === id);
    if (!loan) throw new NotFoundException('Emprunt introuvable');
    return loan;
  }

  async create(data: CreateLoanDto): Promise<Loan> {
    const loans = await this.load();
    const id = loans.reduce((max, l) => Math.max(max, l.id), 0) + 1;
    const loan: Loan = { id, ...this.fields(data) };
    loans.push(loan);
    await this.save(loans);
    return loan;
  }

  async update(id: number, data: CreateLoanDto): Promise<Loan> {
    const loans = await this.load();
    const index = loans.findIndex((l) => l.id === id);
    if (index === -1) throw new NotFoundException('Emprunt introuvable');
    loans[index] = { id, ...this.fields(data) };
    await this.save(loans);
    return loans[index];
  }

  async remove(id: number): Promise<void> {
    const loans = await this.load();
    const kept = loans.filter((l) => l.id !== id);
    if (kept.length === loans.length) throw new NotFoundException('Emprunt introuvable');
    await this.save(kept);
  }
}
