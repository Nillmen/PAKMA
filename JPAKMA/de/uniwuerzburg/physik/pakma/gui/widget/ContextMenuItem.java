package de.uniwuerzburg.physik.pakma.gui.widget;

import javax.swing.*;

/**
 *
 * @see JMenuItem
 * @version $Revision: 1.4 $
 **/

public class ContextMenuItem extends JMenuItem {
    private ContextMenu menu;
    private Object arg;

    public ContextMenuItem( ContextMenu menu, String text ) {
        this( menu, text, null );
    }

    public ContextMenuItem( ContextMenu menu, String text, Object arg ) {
        super( text );
        this.menu = menu;
        this.arg = arg;
    }

    public Widget getWidget() {
        return menu.getWidget();
    }

    public Object getArgument() {
        return arg;
    }

    public ContextMenu getContextMenu() {
        return menu;
    }
}
