package de.uniwuerzburg.physik.pakma.gui.widget;

import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.action.ActionStrategy;

/**
 *
 * @see JMenu
 * @see ContextMenu
 * @version $Revision: 1.5 $
 **/

public class ContextSubmenu extends JMenu {
    private int width;
    private int x0, y0;
    private ContextMenu menu;

    public ContextSubmenu( ContextMenu menu, String text ) {
        super( text );
        this.menu = menu;
    }

    public ContextMenu getMenu() {
        return menu;
    }

    public JMenuItem add( String text, ActionStrategy action ) {
        return add( text, action, null );
    }

    public JMenuItem add( String text, ActionStrategy action, Object arg ) {
        JMenuItem item = new ContextMenuItem( menu, text, arg );
        item.addActionListener( action );
        super.add( item );
        return item;
    }
}
