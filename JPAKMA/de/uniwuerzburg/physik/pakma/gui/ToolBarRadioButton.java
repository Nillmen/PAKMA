package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;
import javax.swing.*;

/**
 * Ziemlich miese L�sung, weil leider JToggleButton und JButton in
 * keiner Verwandtschaftsbeziehung stehen und keiner die F�higkeiten
 * des anderen besitzt. ToolBarButton und ToolBarRadioButton sind
 * daher eineiige Zwillinge, nur von anderen Klassen
 * abgeleitet. L�sung???
 **/

public class ToolBarRadioButton extends JToggleButton
    implements ToolBarButton {
    private String text;
    private Object arg;
    private static final Insets margins =
        new Insets( 0, 0, 0, 0 );

    public ToolBarRadioButton( Icon icon ) {
        this( icon, null );
    }

    public ToolBarRadioButton( Icon icon, String text ) {
        super( text, icon );
        setup( text );
    }

    public ToolBarRadioButton( Icon icon, Object arg ) {
        this( icon, null );
        this.arg = arg;
    }

    public ToolBarRadioButton( String imageFile ) {
        this( new ResourceIcon( imageFile ) );
    }

    public ToolBarRadioButton( String imageFile, String text ) {
        this( new ResourceIcon( imageFile ), text );
    }

    public ToolBarRadioButton( String imageFile, Object arg ) {
        this( new ResourceIcon( imageFile ), arg );
    }

    public ToolBarRadioButton( Action action ) {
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

