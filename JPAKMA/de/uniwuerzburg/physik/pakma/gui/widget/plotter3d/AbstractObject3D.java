package de.uniwuerzburg.physik.pakma.gui.widget.plotter3d;

import java.awt.*;

/**
 * Von dieser abstrakten Klasse m�ssen alle 3D-Objekte abgeleitet werden
 */
public abstract class AbstractObject3D
{
	protected Transform3D tr = new Transform3D();
	protected Engine3D e;

/**
 * Konstruktor f&uuml;r ein 3D-Objekt
 * @param e Die dem Objekt zugeordnete 3D-Engine
 */
	public AbstractObject3D(Engine3D e)
	{
		this.e = e;
	}

/**
 * Wende eine Transformation auf das 3D-Objekt an
 * @param tr Eine Transformation, die auf das Objekt angewendet werden soll
 */
	public void transform(Transform3D tr)
	{
		this.tr = tr;
	}

/**
 * Diese Methode zeichnet ein 3D-Objekt
 * @param g ein Grafikkontext
 */	
	public abstract void draw(Graphics g);

}
