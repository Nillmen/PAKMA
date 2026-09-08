package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;
import javax.swing.*;

/** The point here is that dropping a regular JButton in a
 *  JToolBar (or adding an Action) doesn't give you what
 *  you want -- namely a small button just enclosing the icon,
 *  and with text labels (if any) below the icon, not to the right of it.
 *  1999 Marty Hall, http://www.apl.jhu.edu/~hall/java/
 */

public class ToolBarPushButton extends JButton
    implements ToolBarButton {
    private String text;
    private Object arg;
    private static final Insets margins =
        new Insets( 0, 0, 0, 0 );

    public ToolBarPushButton( Icon icon ) {
        this( icon, null );
    }

    public ToolBarPushButton( Icon icon, String text ) {
        super( text, icon );
        setup( text );
    }

    public ToolBarPushButton( Icon icon, Object arg ) {
        this( icon, null );
        this.arg = arg;
    }

    public ToolBarPushButton( String imageFile ) {
        this( new ResourceIcon( imageFile ) );
    }

    public ToolBarPushButton( String imageFile, String text ) {
        this( new ResourceIcon( imageFile ), text );
    }

    public ToolBarPushButton( String imageFile, Object arg ) {
        this( new ResourceIcon( imageFile ), arg );
    }

    public ToolBarPushButton( Action action ) {
        super( action );
        setup( null );
    }

    protected void setup( String text ) {
        if ( Application.getJavaVersion()<1400 )
            setMargin( margins );
        setVerticalTextPosition( BOTTOM );
        setHorizontalTextPosition( CENTER );
        setText( text );
        this.text = text;
    }

    public void showText() {
        setText( text );
    }

    public void hideText() {
        setText( null );
    }

    public Object getArgument() {
        return arg;
    }

    public void setArgument( Object arg ) {
        this.arg = arg;
    }

    public View getView() {
        if ( getParent() instanceof ToolBar )
            return ((ToolBar)getParent()).getView();
        else
            return null;
    }
}

