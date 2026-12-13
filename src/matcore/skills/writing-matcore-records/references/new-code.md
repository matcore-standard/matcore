# A code without a table

The skill's tables cover a few codes. For any other code, map its inputs yourself by the rules below, and write
the mappings down as you go, in the tables' form, so the work outlives the session.

## Rules

1. **Read the code's own documentation, for the version that was run.** The version is in the run's output.
   Forum posts, tutorials, other tools' documentation and your own memory may help you find an answer; they never
   serve as its source.
2. **Match meanings, not names.** Use a term of the standard only when its definition, in the standard's notes,
   matches what the input does. Quantum ESPRESSO's `cold` smearing is the term Marzari-Vanderbilt although neither
   word appears in it. A concept of the code with no matching term is a user-specified term under the code's own
   name; a setting with no matching Property goes in a comment, e.g. `dft › settings › comment`, or an `x-`
   member. Never invent a Property.
3. **Take units from the documentation.** Keep the code's unit when Annex U has it. Convert a setting only when it
   does not, with an exact factor, and say so in a comment. Stored data keep the unit it is stored in,
   in `minimal › computation › included-quantity › unit`, through `x-gnu:` where Annex U lacks it. Where the
   documentation states no unit, write that it does not and read the unit from the run's output; never assume one.
   "Atomic units" is not a unit until you know whether the code means Rydberg or Hartree units.
4. **Write defaults as values.** An input left unset takes the default the documentation gives for that version.
   Write the value, not the word "default": defaults change between versions.
5. **Check every convention.** The ones that cause most errors:
   - whether 2π is included in a reciprocal length (`dft › settings › k-point-mesh › rule › convention`);
   - the sign of stress against pressure (MatCore takes tension as positive);
   - a smearing width is an energy, not a temperature, and never a condition;
   - a k-point shift is a fraction of the grid step;
   - a starting magnetization may be a moment or a fraction of the electrons;
   - the sign of a total charge;
   - the order of tensor components.
6. **Record what a preset sets.** An input that sets other inputs, e.g. a precision level or a workflow's input
   set, is recorded through the values it sets; the preset itself goes in a comment.
7. **Map each run mode to a computation and a task.** Say which run modes are Single point, Optimization,
   Dynamics or Property calculation, and when one run is two computations, e.g. ab initio MD (DFT and PS) or a
   classical MD run (PIM and PS). One input file may hold several stages; [judgments.md](judgments.md) decides
   how they are split.
8. **Sort each value into its place.** A value the simulation imposes is a condition. A value it measures is a
   result. A value used only in analysis is a parameter of that analysis. The rest are settings.
9. **Leave out what does not change the data.** Parallelization, input and output, and restart controls stay
   out. Values that are not in the input come from the files themselves: the version from the output, checksums
   from the pseudopotential or potential files. Never copy the contents of a licensed file.
10. **Leave out what is unclear.** When the documentation does not settle a mapping, leave the row out or send the
    reader to the output. A short table that is right is worth more than a full one that is half right.
11. **Test the mappings.** Write a record from a real input, preferably from a published dataset, run
    `matcore validate` on it, and note where the source disagrees with itself.

## The draft table

Write your mappings in the form of the skill's own tables, e.g. [vasp.md](vasp.md):

```markdown
# CODE

Source: https://..., read for version X.Y.

| Input | Property | How |
|---|---|---|
| ecut | `dft › settings › wavefunction-representation › kinetic-energy-cutoff` | Unit hartree. No default. |
```

Each row names the input, one Property path as the standard writes it, and how the value is obtained, with its
unit and default. In pipeline mode, also cite the documentation beside each mapping in the emitter's code.

When the record is done, give the draft to the person and suggest that they propose it to the MatCore repository,
https://github.com/matcore-standard/matcore, as an issue or a pull request. A table added there is reviewed by
the committee for the code's method and ships with the next release of the `matcore` package. Do not file
anything yourself.
