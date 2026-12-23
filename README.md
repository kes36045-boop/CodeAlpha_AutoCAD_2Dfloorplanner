# CodeAlpha_AutoCAD_2Dfloorplanner
Create a 2D AutoCAD floor plan for a residential house with at least two bedrooms, a kitchen, living room, and bathroom. Include dimensions, wall thickness, room labels, and consider adding furniture. Deliver the .dwg file and a PDF export.

## Generated deliverables

- `deliverables/Residential_House_Floor_Plan.dxf` - AutoCAD-compatible 1:1 model-space drawing in millimetres.
- `deliverables/Residential_House_Floor_Plan.pdf` - A3 landscape plotted layout at 1:100 with a title block.

Run `python generate_floor_plan.py` to regenerate both files. The script requires `ezdxf` and `reportlab`.

The environment did not provide native AutoCAD/DWG tooling, so the CAD deliverable is supplied as DXF. Open the DXF in AutoCAD and use `SAVEAS` to create the requested `.dwg` file if DWG submission is required.
