namespace Mumei
{
    public enum DieFace
    {
        Attack,
        Defense,
        Heal,
        Move,
        Turn,
        Blank,
        HeavyStrike
    }

    public enum NodeType
    {
        Battle,
        Elite,
        Chest,
        Shop,
        Rest,
        Event,
        Boss
    }

    public enum Facing
    {
        Right = 1,
        Left = -1
    }

    public enum GamePhase
    {
        Title,
        Map,
        Combat,
        Event,
        Reward,
        GameOver,
        Victory
    }

    public enum CombatPhase
    {
        PlayerRoll,
        PlayerAssign,
        PlayerResolve,
        EnemyTurn,
        CheckEnd
    }
}
