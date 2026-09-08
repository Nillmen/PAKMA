//
//  ToolBarToggleButton.java
//  jpakma
//
//  Created by Stefan Schoenberger on Fri Dec 13 2002.
//  Copyright (c) 2002 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.gui;

import java.awt.*;
import javax.swing.*;

public class ToolBarToggleButton extends JToggleButton
    implements ToolBarButton {
    private String text;
    private Object arg;
    private static final Insets margins =
        new Insets( 0, 0, 0, 0 );

    public ToolBarToggleButton( Icon icon ) {
        this( icon, null );
    }

    public ToolBarToggleButton( Icon icon, String text ) {
        super( text, icon );
        setup( text );
    }

    public ToolBarToggleButton( Icon icon, Object arg ) {
        this( icon, null );
        this.arg = arg;
    }

    public ToolBarToggleButton( String imageFile ) {
        this( new ResourceIcon( imageFile ) );
    }

    public ToolBarToggleButton( String imageFile, String text ) {
        this( new ResourceIcon( imageFile ), text );
    }

    public ToolBarToggleButton( String imageFile, Object arg ) {
        this( new ResourceIcon( imageFile ), arg );
    }

    public ToolBarToggleButton( Action action ) {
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
