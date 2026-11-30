import { IsBoolean, IsISO8601, IsNotEmpty, IsOptional, IsString } from 'class-validator';

export class CreateLoanDto {
  @IsString({ message: 'le titre est obligatoire' })
  @IsNotEmpty({ message: 'le titre est obligatoire' })
  title: string;

  @IsString({ message: "l'emprunteur est obligatoire" })
  @IsNotEmpty({ message: "l'emprunteur est obligatoire" })
  borrower: string;

  @IsISO8601({ strict: true }, { message: 'la date doit être au format AAAA-MM-JJ' })
  dueDate: string;

  @IsOptional()
  @IsBoolean({ message: 'returned doit valoir true ou false' })
  returned?: boolean = false;
}
