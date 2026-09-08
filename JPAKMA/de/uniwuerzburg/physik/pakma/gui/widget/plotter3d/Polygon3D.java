package de.uniwuerzburg.physik.pakma.gui.widget.plotter3d;

import java.awt.*;

/**
 * Diese Klasse repr�sentiert ein Dreieck im dreidimensionalen Raum
 * @author Bernhard Gr&ouml;hling
 */
public class Polygon3D extends AbstractObject3D
{
    private Point3D[] polygonPoints;  // Array mit den Eckpunkten
	private Point3D[] rotatedPoints;  // Rotierte Punkte
    private Point3D normal;  // Normalenvektor (steht immer senkrecht zum Polygon)
    private double depth;  // Mittlere Entfernung vom Betrachter
	private int drawMode = Engine3D.FLAT_SHADING;  // WIREFRAME, COLOR oder FLAT_SHADING
    private Color shadeCol;  // Farbe f�r schattierte Darstellung

/**
 * Konstruktor f�r ein Polygon3D-Objekt
 * @param vertices Array mit allen Eckpunkten
 */
  public Polygon3D (Engine3D e, int drawMode, Point3D[] polygonPoints)
  {
		super(e);
		
		this.drawMode = drawMode;
        this.polygonPoints = polygonPoints;

		// rotierte Punkte initialisieren
		int len = polygonPoints.length;
		this.rotatedPoints = new Point3D[len];
		for(int i = 0; i < len; ++i)
		{
			rotatedPoints[i] = new Point3D(polygonPoints[i]);
		}
		
		this.normal = calcNormal();
        this.depth = calcDepth();
  }


public void transform(Transform3D tr) {
	super.transform(tr);
	rotatedPoints = this.e.transform(polygonPoints, this.tr);
    this.normal = calcNormal();
    this.depth = calcDepth();
}

	
/**
 * Implementation der abstrakten Methode draw(Graphics) aus AbstractObject3D
 */
	public void draw(Graphics g)
	{
		Polygon p2d = this.e.project(this);

		switch(this.drawMode)
		{
			case Engine3D.FLAT_SHADING:
			{
	 			g.setColor(this.shadeCol);
				g.fillPolygon(p2d);
			}; break;

			case Engine3D.HIDDEN_LINE_REMOVAL:
			{
				g.setColor(Color.white);
				g.fillPolygon(p2d);
				g.setColor(Color.black);
				g.drawPolygon(p2d);
			}; break;

			case Engine3D.WIREFRAME:
			{
				g.drawPolygon(p2d);
			}; break;
		}			
			
	}


/**
 * Liefert Array mit allen Eckpunkten zur�ck
 * @return polygonPoints Array mit allen Ecken
 */
  public Point3D[] getPolygonPoints()
  {
    return rotatedPoints;
  }

/**
 * Setzt Punkte neu
 * @param vertices Array mit neuen Punkten
 */
  public void setPolygonPoints(Point3D[] polygonPoints)
  {
    this.polygonPoints = polygonPoints;
//    this.normal = calcNormal();
    this.depth = calcDepth();
  }

/**
 * Zugriffsmethode auf die Normale
 */
  public Point3D getNormal()
  {
    return this.normal;
  }

/**
 * Zugriffsmethode auf die durchschnittliche Entfernung vom Ursprung
 * Diese Gr&ouml;&szlig;e wird vom "Painter's Algorithm" f�r die korrekte Darstellung verdeckter Fl&auml;chen ben&ouml;tigt
 */
  public double getDepth()
  {
    return this.depth;
  }


/**
 * Zugriffsmethode auf die Darstellungsweise des Polygons
 */
  public int getDrawMode()
  {
    return this.drawMode;
  }


/**
 * Zugriffsmethode auf die Schattierungsfarbe des Polygons
 */
  public Color getShadeColor()
  {
    return this.shadeCol;
  }


/**
 * Setze Schattierung des Polygons
 */
  public void setShadeColor(Color col)
  {
    this.shadeCol = col;
  }


/**
 * Diese Methode berechnet die Normale des Polygons
 */
  private Point3D calcNormal() // Normale des Polygons berechnen
  {
    // Zwei Kantenvektoren berechnen
    Point3D a = subtractVectors(rotatedPoints[0], rotatedPoints[rotatedPoints.length-1]);
    Point3D b = subtractVectors(rotatedPoints[0], rotatedPoints[1]);

    // Kreuzprodukt aus Kantenvektoren berechnen
    double x = (a.getY() * b.getZ()) - (a.getZ() * b.getY());
    double y = (a.getZ() * b.getX()) - (a.getX() * b.getZ());
    double z = (a.getX() * b.getY()) - (a.getY() * b.getX());

    return new Point3D(x, y, z);
  }

/**
 * Diese Methode bestimmt die durchschnittliche Entfernung des Polygons vom Ursprung
 */
  public double calcDepth()
  {
    double depth = 0;
    int numpoints = rotatedPoints.length;
		for (int i = 0; i < numpoints; i++)
    {
      depth += rotatedPoints[i].getY();
    }
    depth = depth / numpoints;
    return depth;
  }

/**
 * Methode, die den Differenzvektor bestimmt
 */
  private Point3D subtractVectors(Point3D a, Point3D b)
  {
    double x = a.getX() - b.getX();
    double y = a.getY() - b.getY();
    double z = a.getZ() - b.getZ();
    return new Point3D(x, y, z);
  }
}
