"""PETG back, moving loop and floor. Bed orientation. No reference bodies."""
import cadquery as cq
from model.pixel_harbour.harbour import print_parts

result=cq.Compound.makeCompound(list(print_parts().values()))
