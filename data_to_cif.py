from ase.io import read, write

# Read LAMMPS data file
atoms = read("in.data", format="lammps-data", atom_style="atomic")

# Write CIF file
write("structure.cif", atoms)

print(f"CIF generated: {len(atoms)} atoms")
