package de.uniwuerzburg.physik.pakma.gui.action;

import java.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;

public abstract class CPTools {
    public static boolean hasChanged( View v ) {
        HasChangedVisitor hcv = new HasChangedVisitor();
        visitAllCPs( v, hcv );
        return hcv.hasChanged();
    }

    public static void clearUndoLists( View v ) {
        visitAllCPs( v, new ClearUndoVisitor() );
    }

    protected static void visitAllCPs( View v, CPVisitor cpv ) {
        cpv.visit( v.getCommandProcessor() );
        Iterator i = v.getSubViews();
        while ( i.hasNext() ) {
            v = (View)i.next();
            cpv.visit( v.getCommandProcessor() );
        }
    }

    protected static class HasChangedVisitor implements CPVisitor {
        private boolean changed = false;

        public void visit( CommandProcessor c ) {
            if ( !c.getUndoEntries().isEmpty() )
                changed |= true;
        }

        public boolean hasChanged() {
            return changed;
        }
    }

    protected static class ClearUndoVisitor implements CPVisitor {
        public void visit( CommandProcessor c ) {
            c.clear();
        }
    }
}
