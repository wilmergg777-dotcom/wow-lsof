.class public final Lio/avm/r7/p;
.super Ljava/lang/Object;
.source "SourceFile"

# interfaces
.implements Ljava/lang/Runnable;


# instance fields
.field public final synthetic a:Lorg/json/JSONObject;

.field public final synthetic b:Lio/avm/r7/q;


# direct methods
.method public constructor <init>(Lio/avm/r7/q;Lorg/json/JSONObject;)V
    .locals 0

    .line 1
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    .line 2
    .line 3
    .line 4
    iput-object p1, p0, Lio/avm/r7/p;->b:Lio/avm/r7/q;

    .line 5
    .line 6
    iput-object p2, p0, Lio/avm/r7/p;->a:Lorg/json/JSONObject;

    .line 7
    .line 8
    return-void
.end method


# virtual methods
.method public final run()V
    .locals 3

    .line 1
    iget-object v0, p0, Lio/avm/r7/p;->b:Lio/avm/r7/q;

    .line 2
    .line 3
    iget-object v1, v0, Lio/avm/r7/q;->c:Landroid/content/pm/PackageInfo;

    .line 4
    .line 5
    iget-object v1, v1, Landroid/content/pm/PackageInfo;->versionName:Ljava/lang/String;

    .line 6
    .line 7
    iget-object v2, p0, Lio/avm/r7/p;->a:Lorg/json/JSONObject;

    .line 8
    .line 9
    iget-object v0, v0, Lio/avm/r7/q;->a:Landroid/content/SharedPreferences;

    .line 10
    .line 11
    invoke-static {v1, v2, v0}, Lio/avm/r7/c;->b(Ljava/lang/String;Lorg/json/JSONObject;Landroid/content/SharedPreferences;)V

    .line 12
    .line 13
    .line 14
    return-void
.end method
