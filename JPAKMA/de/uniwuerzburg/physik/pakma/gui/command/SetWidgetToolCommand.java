package de.uniwuerzburg.physik.pakma.gui.command;


import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;


/**
 * Describe class <code>SetWidgetToolCommand</code> here.
 *
 * @version $Revision: 1.3 $
 * @see UnrevertibleCommand
 **/

public class SetWidgetToolCommand extends UnrevertibleCommand {
    private View view;
    private Object tool;
    private boolean deselect;

    public SetWidgetToolCommand( View view, Object tool ) {
        this( view, tool, false );
    }

    public SetWidgetToolCommand( View view, Object tool, boolean deselect ) {
        this.view = view;
        this.tool = tool;
        this.deselect = deselect;
    }

    protected void doIt() {
        if ( deselect ) {
            WidgetPanel wp = (WidgetPanel)view.getAttribute( View.VIEW_ATTR_CANVAS );
            if ( wp!=null )
                wp.setSelection( null );
        }
        view.setAttribute( View.VIEW_ATTR_TOOL, tool );
    }

    public String getDescription() {
        return "Tool selection";
    }
}




